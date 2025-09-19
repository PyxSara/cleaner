# cleaner

Minimal directory scanner to detect potentially corrupted images, PDFs, and audio files.

## Features
- Image / PDF / audio integrity checks (Pillow, pikepdf, mutagen)
- Oversized image detection (configurable threshold)
- Simple CLI and lightweight CustomTkinter GUI
- Safe delete to recycle bin (GUI)
- Configurable via CLI flags or environment variables

## Installation (editable dev)
```powershell
python -m pip install -e .
```

## CLI Usage
```powershell
cleaner scan C:\path\to\dir
cleaner scan C:\path\to\dir --json
cleaner scan C:\path\to\dir --max-image-pixels 60000000 --ignore-oversize
cleaner scan C:\path\to\dir --no-audio
```

Environment variable overrides:
- `CLEANER_MAX_IMAGE_PIXELS` (integer)
- `CLEANER_ENABLE_IMAGE` / `CLEANER_ENABLE_PDF` / `CLEANER_ENABLE_AUDIO` (1/0/true/false)
- `CLEANER_OVERSIZE_AS_ERROR` (true/false)

## GUI
```powershell
cleaner --gui
# or
python -m cfc.gui
```
Select a folder, click Scan. Select a result line and click "Delete Selected" to send to trash.

## PyInstaller Build
```powershell
python -m pip install pyinstaller
pyinstaller cleaner_gui.spec
# Result: dist/cleaner-gui/cleaner-gui.exe (or single EXE depending on mode)
```

## Publishing (Optional)
1. Build artifacts:
```powershell
python -m pip install build twine
python -m build
```
2. Upload to TestPyPI:
```powershell
python -m twine upload --repository testpypi dist/*
```
3. Install from TestPyPI to verify.
4. Upload to PyPI:
```powershell
python -m twine upload dist/*
```
If the name `cleaner` is taken, adjust `name` in `pyproject.toml`.

## License
MIT
