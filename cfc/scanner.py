"""Core scanning logic for corrupted files.

Configuration:
 - Max image pixels threshold (oversized images flagged instead of Pillow warning)
 - Enable/disable individual media type checks
 - Treat oversize as finding or ignore

Configuration precedence (first found wins):
 1. Explicit function parameters (scan(..., config=...))
 2. Environment variables (CLEANER_MAX_IMAGE_PIXELS, CLEANER_ENABLE_IMAGE, etc.)
 3. Defaults defined in Settings dataclass
"""
from __future__ import annotations
from dataclasses import dataclass
import os
import warnings
from pathlib import Path
from typing import Iterable, List

@dataclass
class Finding:
    path: Path
    kind: str
    reason: str

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff"}
AUDIO_EXT = {".mp3", ".flac", ".ogg", ".wav", ".m4a"}
PDF_EXT = {".pdf"}

# Optional imports (graceful degradation)
try:
    from PIL import Image, ImageFile  # type: ignore
except Exception:  # pragma: no cover
    Image = None  # type: ignore
    ImageFile = None  # type: ignore

try:
    import pikepdf  # type: ignore
except Exception:  # pragma: no cover
    pikepdf = None  # type: ignore

try:
    import mutagen  # type: ignore
except Exception:  # pragma: no cover
    mutagen = None  # type: ignore  # pragma: no cover


def iter_files(root: Path) -> Iterable[Path]:
    for p in root.rglob('*'):
        if p.is_file():
            yield p

@dataclass
class Settings:
    max_image_pixels: int | None = 90_000_000  # slightly above Pillow default 89,478,485
    enable_image: bool = True
    enable_pdf: bool = True
    enable_audio: bool = True
    oversize_as_error: bool = True

    @classmethod
    def from_env(cls) -> "Settings":
        def get_bool(env_key: str, default: bool) -> bool:
            v = os.getenv(env_key)
            if v is None:
                return default
            return v.lower() in {"1", "true", "yes", "on"}
        max_pixels_env = os.getenv("CLEANER_MAX_IMAGE_PIXELS")
        max_pixels = None
        if max_pixels_env:
            try:
                max_pixels = int(max_pixels_env)
            except ValueError:
                max_pixels = None
        return cls(
            max_image_pixels=max_pixels if max_pixels is not None else cls.max_image_pixels,
            enable_image=get_bool("CLEANER_ENABLE_IMAGE", cls.enable_image),
            enable_pdf=get_bool("CLEANER_ENABLE_PDF", cls.enable_pdf),
            enable_audio=get_bool("CLEANER_ENABLE_AUDIO", cls.enable_audio),
            oversize_as_error=get_bool("CLEANER_OVERSIZE_AS_ERROR", cls.oversize_as_error),
        )

def effective_settings(user: Settings | None) -> Settings:
    base = Settings.from_env()
    if user is None:
        return base
    # Override only provided attributes (dataclass simple merge)
    for f in ("max_image_pixels","enable_image","enable_pdf","enable_audio","oversize_as_error"):
        val = getattr(user, f)
        setattr(base, f, val)
    return base

def check_image(path: Path, cfg: Settings) -> str | None:
    if Image is None or not cfg.enable_image:
        return None
    if ImageFile is not None:
        ImageFile.LOAD_TRUNCATED_IMAGES = True  # type: ignore
    try:
        with warnings.catch_warnings(record=True) as wlist:
            warnings.simplefilter("always")
            with Image.open(path) as im:
                # crude oversize check before verify to short-circuit
                if cfg.max_image_pixels and (im.width * im.height) > cfg.max_image_pixels:
                    return "Image too large" if cfg.oversize_as_error else None
                im.verify()
        for w in wlist:
            cname = getattr(w.category, "__name__", "")
            if "DecompressionBombWarning" in cname:
                return "Image too large (potential decompression bomb)" if cfg.oversize_as_error else None
        return None
    except Exception as e:  # pragma: no cover
        name = e.__class__.__name__
        if "DecompressionBomb" in name or "DecompressionBomb" in str(e):
            return "Image too large (potential decompression bomb)" if cfg.oversize_as_error else None
        return f"Image error: {name}"

def check_pdf(path: Path, cfg: Settings) -> str | None:
    if pikepdf is None or not cfg.enable_pdf:
        return None
    try:
        with pikepdf.open(path):
            return None
    except Exception as e:  # pragma: no cover
        return f"PDF error: {e.__class__.__name__}"

def check_audio(path: Path, cfg: Settings) -> str | None:
    if mutagen is None or not cfg.enable_audio:
        return None
    try:
        mutagen.File(path)
        return None
    except Exception as e:  # pragma: no cover
        return f"Audio error: {e.__class__.__name__}"

def scan(root: str | Path, config: Settings | None = None) -> List[Finding]:
    cfg = effective_settings(config)
    root_path = Path(root)
    findings: List[Finding] = []
    if not root_path.exists():
        return findings
    for f in iter_files(root_path):
        ext = f.suffix.lower()
        reason = None
        if ext in IMAGE_EXT and cfg.enable_image:
            reason = check_image(f, cfg)
            kind = "image"
        elif ext in PDF_EXT and cfg.enable_pdf:
            reason = check_pdf(f, cfg)
            kind = "pdf"
        elif ext in AUDIO_EXT and cfg.enable_audio:
            reason = check_audio(f, cfg)
            kind = "audio"
        else:
            continue
        if reason:
            findings.append(Finding(f, kind, reason))
    return findings

__all__ = [
    "Finding",
    "scan",
    "Settings",
]
