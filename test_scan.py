import sys
import threading
import queue
from pathlib import Path
from cfc.controller import ScanController

# Simple headless test harness to exercise ScanController without GUI.

def main():
    if len(sys.argv) < 2:
        print("Usage: python test_scan.py <folder>")
        return
    folder = Path(sys.argv[1])
    if not folder.is_dir():
        print(f"Not a folder: {folder}")
        return

    allowed = ['.jpg','.jpeg','.png','.bmp','.gif','.tiff','.psd','.txt','.pdf','.docx','.xlsx','.pptx','.mp3']
    ctrl = ScanController()
    stop_flag = threading.Event()
    pause_flag = threading.Event()
    q = queue.Queue()

    encrypted = []
    corrupted = []

    def log_cb(rec: dict):
        # print minimal log line
        print(f"LOG {rec['status']}: {rec['path']} - {rec['reason']}")

    ctrl.scan(
        folder_path=str(folder),
        allowed_exts=allowed,
        stop_flag=stop_flag,
        pause_flag=pause_flag,
        result_queue=q,
        log_callback=log_cb
    )

    # Drain events
    while not q.empty():
        kind, payload = q.get()
        if kind == 'encrypted':
            encrypted.append(payload)
        elif kind == 'corrupted':
            corrupted.append(payload)
        elif kind == 'progress':
            if payload['total']:
                print(f"Progress: {payload['scanned']}/{payload['total']} ({payload['ratio']*100:.1f}%)")
        elif kind == 'done':
            print(f"Done in {payload['elapsed']:.2f}s (stopped={payload['stopped']})")

    print(f"Encrypted: {len(encrypted)} | Corrupted: {len(corrupted)}")
    if corrupted:
        print("Sample corrupted:")
        for c in corrupted[:5]:
            print(" -", c['path'], '|', c['reason'])

if __name__ == '__main__':
    main()
