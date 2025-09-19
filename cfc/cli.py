"""CLI entry point."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from .scanner import scan, Settings
from . import get_version

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="cleaner", description="Corrupted file cleaner")
    sub = p.add_subparsers(dest="cmd")

    scan_p = sub.add_parser("scan", help="Scan a directory")
    scan_p.add_argument("path", type=str, help="Directory to scan")
    scan_p.add_argument("--json", action="store_true", help="Output JSON")
    scan_p.add_argument("--max-image-pixels", type=int, default=None, help="Override max image pixels threshold")
    scan_p.add_argument("--no-image", action="store_true", help="Disable image checks")
    scan_p.add_argument("--no-pdf", action="store_true", help="Disable PDF checks")
    scan_p.add_argument("--no-audio", action="store_true", help="Disable audio checks")
    scan_p.add_argument("--ignore-oversize", action="store_true", help="Do not treat oversized images as findings")

    p.add_argument("--version", action="store_true", help="Show version")
    p.add_argument("--gui", action="store_true", help="Launch GUI")
    return p

def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.version:
        print(get_version())
        return 0
    if args.gui:
        from . import gui
        gui.main()
        return 0
    if args.cmd == "scan":
        cfg = Settings(
            max_image_pixels=args.max_image_pixels if args.max_image_pixels is not None else Settings().max_image_pixels,
            enable_image=not args.no_image,
            enable_pdf=not args.no_pdf,
            enable_audio=not args.no_audio,
            oversize_as_error=not args.ignore_oversize,
        )
        findings = scan(args.path, config=cfg)
        if args.json:
            print(json.dumps([{
                "path": str(f.path),
                "kind": f.kind,
                "reason": f.reason
            } for f in findings], indent=2))
        else:
            if not findings:
                print("No corrupted files found")
            else:
                for f in findings:
                    print(f"{f.path}\t{f.kind}\t{f.reason}")
        return 0
    parser.print_help()
    return 1

if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
