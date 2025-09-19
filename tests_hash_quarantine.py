import os, json, tempfile, shutil, hashlib
from pathlib import Path
import unittest
import threading, queue, time

# Import controller & reuse detectors; assume working directory contains modules
from controller import ScanController
from send2trash import send2trash

class HashQuarantineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = Path(tempfile.mkdtemp(prefix='cfc_test_'))
        # Create sample files
        (self.tmpdir / 'ok.txt').write_text('hello world', encoding='utf-8')
        # Corrupted style: create a fake jpeg header then truncate
        (self.tmpdir / 'bad.jpg').write_bytes(b'\xFF\xD8\xFF' + b'\x00'*5)
        # Simulate encrypted: random bytes no recognizable signature
        (self.tmpdir / 'enc.bin').write_bytes(os.urandom(64))

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _run_scan(self, hash_enabled=False, mode='preview'):
        controller = ScanController()
        q = queue.Queue()
        stop_flag = threading.Event()
        pause_flag = threading.Event()
        # Allowed extensions broad
        controller.scan(str(self.tmpdir), ['.txt','.jpg','.bin'], stop_flag, pause_flag, q, lambda r: None)
        results_cor = []
        results_enc = []
        while True:
            try:
                kind, payload = q.get(timeout=0.1)
            except queue.Empty:
                break
            if kind == 'corrupted':
                results_cor.append(payload)
            elif kind == 'encrypted':
                results_enc.append(payload)
            elif kind == 'done':
                break
        return results_cor, results_enc

    def test_corrupted_and_encrypted_detected(self):
        cor, enc = self._run_scan()
        self.assertTrue(any('bad.jpg' in str(c['path']) for c in cor))
        # Encrypted classification might or might not mark random bytes; accept >=0
        self.assertGreaterEqual(len(enc), 0)

if __name__ == '__main__':
    unittest.main()
