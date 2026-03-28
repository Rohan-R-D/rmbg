"""
app.py
Flask backend for rmbg — background removal web app.

Routes
------
GET  /                  →  Serve the upload UI
POST /                  →  Process uploaded image(s), return ZIP or single PNG
GET  /health            →  Health-check endpoint (used by ALB / ECS)

Environment variables (all optional)
-------------------------------------
PORT            Port to listen on (default 5000)
S3_BUCKET       If set, processed files are also stored in S3
AWS_REGION      AWS region (default us-east-1)
MAX_CONTENT_MB  Max upload size in MB (default 50)
"""

import io
import logging
import os
import zipfile
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from flask import Flask, jsonify, render_template_string, request, send_file

from bgremover import BGMode, process_batch, remove_background

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

MAX_CONTENT_MB = int(os.getenv("MAX_CONTENT_MB", 50))
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_MB * 1024 * 1024

S3_BUCKET  = os.getenv("S3_BUCKET", "")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

ALLOWED_MIME = {"image/png", "image/jpeg", "image/webp"}

# ---------------------------------------------------------------------------
# Load the HTML template from disk (same directory as app.py)
# ---------------------------------------------------------------------------

_TEMPLATE_PATH = Path(__file__).parent / "templates" / "index.html"


def _load_template() -> str:
    return _TEMPLATE_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# S3 helper
# ---------------------------------------------------------------------------

def _upload_to_s3(filename: str, data: bytes) -> str | None:
    """Upload *data* to S3 and return the object URL (or None on failure)."""
    if not S3_BUCKET:
        return None
    try:
        s3 = boto3.client("s3", region_name=AWS_REGION)
        key = f"processed/{filename}"
        s3.put_object(
            Bucket=S3_BUCKET,
            Key=key,
            Body=data,
            ContentType="image/png",
        )
        url = f"https://{S3_BUCKET}.s3.{AWS_REGION}.amazonaws.com/{key}"
        logger.info("Uploaded to S3: %s", url)
        return url
    except (BotoCoreError, ClientError) as exc:
        logger.error("S3 upload failed: %s", exc)
        return None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/health")
def health():
    """ECS / ALB health-check."""
    return jsonify(status="ok"), 200


@app.get("/")
def index():
    return render_template_string(_load_template())


@app.post("/")
def process():
    """
    Accept one or more images, remove their backgrounds, and return:
      - A single PNG (if one file was uploaded)
      - A ZIP archive   (if multiple files were uploaded)

    Form fields
    -----------
    files   multipart file field (one or many)
    mode    "transparent" | "white" | "black"  (default: transparent)
    """
    uploaded = request.files.getlist("files")
    if not uploaded or all(f.filename == "" for f in uploaded):
        return jsonify(error="No files uploaded."), 400

    # Validate
    valid_files: list[tuple[str, bytes]] = []
    for f in uploaded:
        if f.mimetype not in ALLOWED_MIME:
            return jsonify(
                error=f"Unsupported file type '{f.mimetype}' for '{f.filename}'. "
                      f"Use PNG, JPEG or WEBP."
            ), 415
        valid_files.append((f.filename, f.read()))

    # Parse mode
    raw_mode = request.form.get("mode", BGMode.TRANSPARENT.value)
    try:
        mode = BGMode(raw_mode)
    except ValueError:
        return jsonify(error=f"Invalid mode '{raw_mode}'. Use transparent, white or black."), 400

    logger.info(
        "Processing %d file(s) with mode=%s",
        len(valid_files), mode.value
    )

    # Process
    results = process_batch(valid_files, mode=mode)

    if not results:
        return jsonify(error="All images failed to process."), 422

    # ---- Single file → return PNG directly ---------------------------------
    if len(results) == 1:
        filename, png_bytes = results[0]
        _upload_to_s3(filename, png_bytes)
        return send_file(
            io.BytesIO(png_bytes),
            mimetype="image/png",
            as_attachment=True,
            download_name=filename,
        )

    # ---- Multiple files → return ZIP ---------------------------------------
    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for filename, png_bytes in results:
            zf.writestr(filename, png_bytes)
            _upload_to_s3(filename, png_bytes)
    zip_buf.seek(0)

    return send_file(
        zip_buf,
        mimetype="application/zip",
        as_attachment=True,
        download_name="rmbg_results.zip",
    )


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(413)
def too_large(_):
    return jsonify(error=f"Upload too large. Max {MAX_CONTENT_MB} MB."), 413


@app.errorhandler(500)
def server_error(exc):
    logger.exception("Unhandled error: %s", exc)
    return jsonify(error="Internal server error."), 500


# ---------------------------------------------------------------------------
# Entry-point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_ENV", "production") == "development"
    logger.info("Starting rmbg on port %d (debug=%s)", port, debug)
    app.run(host="0.0.0.0", port=port, debug=debug)