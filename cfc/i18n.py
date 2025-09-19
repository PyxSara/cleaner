"""Simple localization loader."""
from __future__ import annotations
import json, importlib.resources as ir, threading, time, os
from pathlib import Path
from typing import Dict

_LOCALES: Dict[str, Dict[str,str]] = {}
_LOCK = threading.RLock()

BUILTIN_PACKAGE = "cfc.locales"

def load_locales(external_dir: str | None = None):
    with _LOCK:
        _LOCALES.clear()
        # built-in
        try:
            package_root = ir.files("cfc") / "locales"
            for p in package_root.iterdir():
                if p.suffix == ".json":
                    _LOCALES[p.stem] = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            pass
        # external override
        if external_dir and os.path.isdir(external_dir):
            for p in Path(external_dir).glob("*.json"):
                try:
                    _LOCALES[p.stem] = json.loads(p.read_text(encoding="utf-8"))
                except Exception:
                    continue

def t(key: str, locale: str = "en", default: str | None = None) -> str:
    with _LOCK:
        return _LOCALES.get(locale, {}).get(key, default or key)

# Preload
load_locales()
