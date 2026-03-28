"""
bgremover.py
Core background-removal logic using rembg.

Supports three output modes:
  - "transparent"  →  PNG with alpha channel (default)
  - "white"        →  PNG composited on pure white
  - "black"        →  PNG composited on pure black
"""

import io
import logging
from enum import Enum
from typing import Optional

from PIL import Image
from rembg import remove, new_session

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants / Types
# ---------------------------------------------------------------------------

class BGMode(str, Enum):
    TRANSPARENT = "transparent"
    WHITE       = "white"
    BLACK       = "black"


# Pre-load the model session once at import time so the first request
# doesn't pay the cold-start cost.
_SESSION: Optional[object] = None

def _get_session():
    global _SESSION
    if _SESSION is None:
        logger.info("Loading rembg model session (u2net)…")
        _SESSION = new_session("u2net")
        logger.info("Model session ready.")
    return _SESSION


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def remove_background(
    image_bytes: bytes,
    mode: BGMode = BGMode.TRANSPARENT,
) -> bytes:
    """
    Remove the background from *image_bytes* and return processed PNG bytes.

    Args:
        image_bytes:  Raw bytes of the input image (PNG / JPEG / WEBP).
        mode:         Output background mode.

    Returns:
        PNG bytes of the processed image.

    Raises:
        ValueError:  If the input cannot be decoded as an image.
        RuntimeError: If background removal fails unexpectedly.
    """
    # ---- decode input -------------------------------------------------------
    try:
        src = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    except Exception as exc:
        raise ValueError(f"Cannot decode image: {exc}") from exc

    # ---- remove background --------------------------------------------------
    try:
        rgba: Image.Image = remove(src, session=_get_session())
    except Exception as exc:
        raise RuntimeError(f"Background removal failed: {exc}") from exc

    # ---- composite onto background colour -----------------------------------
    result = _apply_background(rgba, mode)

    # ---- encode to PNG bytes ------------------------------------------------
    buf = io.BytesIO()
    result.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def process_batch(
    files: list[tuple[str, bytes]],   # [(original_filename, raw_bytes), …]
    mode: BGMode = BGMode.TRANSPARENT,
) -> list[tuple[str, bytes]]:
    """
    Process multiple images, returning [(output_filename, png_bytes), …].
    Images that fail are logged and skipped (no exception raised for the batch).
    """
    results = []
    for filename, raw in files:
        try:
            out_bytes = remove_background(raw, mode=mode)
            out_name  = _output_filename(filename)
            results.append((out_name, out_bytes))
            logger.info("Processed: %s → %s", filename, out_name)
        except (ValueError, RuntimeError) as exc:
            logger.error("Skipping %s — %s", filename, exc)
    return results


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _apply_background(rgba: Image.Image, mode: BGMode) -> Image.Image:
    """Composite *rgba* image onto the chosen background."""
    if mode == BGMode.TRANSPARENT:
        return rgba

    colour = (255, 255, 255, 255) if mode == BGMode.WHITE else (0, 0, 0, 255)
    background = Image.new("RGBA", rgba.size, colour)
    background.paste(rgba, mask=rgba.split()[3])   # use alpha as mask
    return background.convert("RGB")               # drop alpha for solid bgs


def _output_filename(original: str) -> str:
    """Turn e.g. 'photo.jpg' → 'photo_rmbg.png'."""
    stem = original.rsplit(".", 1)[0] if "." in original else original
    return f"{stem}_rmbg.png"