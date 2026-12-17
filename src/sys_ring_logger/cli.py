"""CLI for sys-ring-logger."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from . import __version__
from .core import RotatingLogger


def build_parser():
    p = argparse.ArgumentParser(prog="sys-ring-logger", description="Rotating logger demo.")
    p.add_argument("--log", default=None)
    p.add_argument("--max-bytes", type=int, default=200)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    log_path = args.log or str(Path(tempfile.gettempdir()) / "ring-demo.log")
    with RotatingLogger(log_path, max_bytes=args.max_bytes, backup_count=2) as logger:
        for i in range(8):
            logger.info(f"message-{i}", index=i)
        archives = logger.archives()
    result = {
        "archives": archives,
        "current_lines": len(Path(log_path).read_text(encoding="utf-8").splitlines()),
    }
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
