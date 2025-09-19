# Contributing Guide

Thanks for your interest in improving Corrupted File Cleaner (cfc)!

## 📦 Environment Setup
1. Clone the repository
2. (Recommended) Create a virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. Install dependencies (editable mode):
   ```powershell
   pip install -e .
   ```

## 🧪 Running Tests
```powershell
python -m unittest discover -v
```
Add focused tests near related modules; prefer fast, deterministic heuristics.

## 🌐 Localization
- Locale JSON files live in `locales/` (e.g., `en.json`, `tr.json`, `ku.json`).
- To add a language: copy `locale_export_template.py` output and fill values.
- Run validator:
  ```powershell
  cfc-locale-validate
  ```

## 🔌 Plugins (Detectors)
- Drop a `.py` file into `detectors_plugins/`.
- Provide either:
  ```python
  def register(registry: dict):
      registry['.foo'] = my_detector
  # or
  DETECTORS = {'.foo': my_detector}
  ```
- A detector function signature:
  ```python
  def my_detector(path: Path) -> tuple[str, str]:
      # return (status, reason)
      return 'ok', ''
  ```
  Status must be one of: `ok`, `corrupted`, `encrypted`.

## 🧩 Code Style
- Follow standard Python style (PEP8-ish). Keep functions small & side‑effect free.
- Avoid heavy dependencies; keep scans fast.

## 🔐 Trust & Safety Principles
- Never modify files until post-scan action phase.
- Provide explainable reasons for classifications.
- Ensure quarantined paths are reversible.

## 🚀 Submitting Changes
1. Fork & create a feature branch.
2. Add/adjust tests.
3. Run tests & locale validation.
4. Open a PR describing rationale + screenshots (for UI changes).

## 🗺 Roadmap Ideas
See README “Future Enhancement Recommendations”. Feel free to propose new ones.

## 🙏 Thanks
Your contributions help build a safer workflow for users handling damaged or suspicious files.
