from pathlib import Path
from cfc.scanner import scan

def test_empty_tmp(tmp_path: Path):
    res = scan(tmp_path)
    assert res == []
