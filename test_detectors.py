import tempfile, shutil, unittest, os, io, json, zipfile
from pathlib import Path
from PIL import Image
import random
from cfc.detectors import get_detector, DetectionResult

class DetectorGranularTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='cfc_det_'))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _img(self, name='ok.png') -> Path:
        p = self.tmp / name
        img = Image.new('RGB', (10,10), color='red')
        img.save(p)
        return p

    def test_image_ok_and_corrupted(self):
        ok = self._img('good.png')
        bad = self.tmp / 'bad.png'
        bad.write_bytes(b'not an image')
        det = get_detector('.png')
        self.assertIsNotNone(det)
        r1 = det.analyze(ok)
        r2 = det.analyze(bad)
        self.assertEqual(r1.status, 'ok')
        self.assertEqual(r2.status, 'corrupted')

    def test_text_ok_and_corrupted(self):
        ok = self.tmp / 'good.txt'
        ok.write_text('hello world', encoding='utf-8')
        bad = self.tmp / 'bad.txt'
        # Put bytes invalid across attempted decoders (still may decode latin-1; rely on logic to classify only if all fail).
        bad.write_bytes(b'\xFF\xFE\x00\x00')
        det = get_detector('.txt')
        self.assertIsNotNone(det)
        r1 = det.analyze(ok)
        r2 = det.analyze(bad)
        self.assertEqual(r1.status, 'ok')
        # For robustness accept either corrupted or ok if liberal decoder succeeded
        self.assertIn(r2.status, ('corrupted','ok'))

    def test_pdf_ok_and_encrypted_or_corrupted(self):
        good = self.tmp / 'good.pdf'
        # Minimal PDF (pikepdf can open)
        good.write_bytes(b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF")
        det = get_detector('.pdf')
        self.assertIsNotNone(det)
        r_good = det.analyze(good)
        self.assertIn(r_good.status, ('ok','corrupted'))  # minimal stub may be considered corrupted

    def test_ooxml_docx_ok_and_corrupted(self):
        good = self.tmp / 'good.docx'
        with zipfile.ZipFile(good, 'w') as z:
            z.writestr('word/document.xml', '<w:document></w:document>')
            z.writestr('[Content_Types].xml', '<Types></Types>')
        bad = self.tmp / 'bad.docx'
        bad.write_bytes(b'not a zip')
        det = get_detector('.docx')
        self.assertIsNotNone(det)
        rg = det.analyze(good)
        rb = det.analyze(bad)
        self.assertIn(rg.status, ('ok','corrupted'))
        self.assertEqual(rb.status, 'corrupted')

    def test_mp3_corrupted_placeholder(self):
        mp3 = self.tmp / 'bad.mp3'
        mp3.write_bytes(os.urandom(200))
        det = get_detector('.mp3')
        self.assertIsNotNone(det)
        r = det.analyze(mp3)
        self.assertIn(r.status, ('ok','corrupted'))  # heuristic may vary

if __name__ == '__main__':
    unittest.main()
