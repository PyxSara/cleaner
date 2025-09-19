"""Cleaner package init (simple variant)."""
from importlib.metadata import version as _version, PackageNotFoundError

try:  # pragma: no cover
	__version__ = _version("cleaner")
except PackageNotFoundError:  # while in editable mode
	__version__ = "0.1.0"

def get_version() -> str:
	return __version__

__all__ = ["__version__", "get_version"]
