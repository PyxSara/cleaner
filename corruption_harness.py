"""Simple harness to create a temporary test folder with some valid and intentionally
corrupted files so you can validate the detector logic without risking real data.

Usage (PowerShell):
  python corruption_harness.py -o testdata --count 3
Then open the GUI and select the generated folder.
"""
from __future__ import annotations
import argparse
import random
import shutil
from pathlib import Path
from PIL import Image
import io
import zipfile

TXT_SAMPLE = "Hello world! This is a clean text file.\n"


def make_ok_image(path: Path):
    img = Image.new('RGB', (128, 128), (random.randint(0,255), 40, 90))
    img.save(path, format='PNG')


def make_corrupt_image(path: Path):
    # Write partial PNG header only
    path.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00")


def make_ok_txt(path: Path):
    path.write_text(TXT_SAMPLE, encoding='utf-8')


def make_corrupt_txt(path: Path):
    # Random binary that likely fails UTF-8/CP1252 decode
    path.write_bytes(bytes([random.randint(0,255) for _ in range(64)]))


def make_ok_pdf(path: Path):
    # Minimal valid PDF skeleton
    content = b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Count 0/Kids[]>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF"
    path.write_bytes(content)


def make_corrupt_pdf(path: Path):
    path.write_text("%PDF-FAKE broken", encoding='ascii')


def make_ok_docx(path: Path):
    with zipfile.ZipFile(path, 'w') as z:
        z.writestr('word/document.xml', '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body/></w:document>')
        z.writestr('[Content_Types].xml', '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')


def make_corrupt_docx(path: Path):
    path.write_bytes(b"PK\x03\x04BADZIP")


def build_dataset(base: Path, count: int):
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True)
    good = base / 'good'
    bad = base / 'bad'
    good.mkdir(); bad.mkdir()
    for i in range(count):
        make_ok_image(good / f'image_ok_{i}.png')
        make_ok_txt(good / f'text_ok_{i}.txt')
        make_ok_pdf(good / f'doc_ok_{i}.pdf')
        make_ok_docx(good / f'doc_ok_{i}.docx')
        # corrupted
        make_corrupt_image(bad / f'image_bad_{i}.png')
        make_corrupt_txt(bad / f'text_bad_{i}.txt')
        make_corrupt_pdf(bad / f'doc_bad_{i}.pdf')
        make_corrupt_docx(bad / f'doc_bad_{i}.docx')
    return base


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-o','--output', type=Path, default=Path('test_corrupt_dataset'))
    ap.add_argument('--count', type=int, default=2, help='Pairs of good/bad examples per type')
    args = ap.parse_args()
    folder = build_dataset(args.output, args.count)
    print(f'Created dataset at {folder.resolve()}')
    print('Structure:')
    for p in folder.rglob('*'):
        print(' ', p.relative_to(folder))
    print('\nNow run GUI and select this folder to test detection.')

if __name__ == '__main__':
    main()
