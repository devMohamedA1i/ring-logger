# sys-ring-logger

Size- and time-rotating structured (JSON-lines) log writer with gzip archival and retention limits. Written in Python for systems utilities, schedulers, and process management, it runs locally and its test suite is fully testable offline.

## Problem

Unbounded logs fill disks. This writer rotates by size or age, gzips archives, and prunes beyond a retention count while emitting structured JSON lines.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo rotation:

```bash
sys-ring-logger --log app.log --max-bytes 200 --json
```

3. Python API:

```bash
python3 -c "from sys_ring_logger import RotatingLogger; l=RotatingLogger('app.log'); l.info('hi', x=1); l.close(); print(open('app.log').read())"
```

## Architecture

Each log call appends a JSON entry; exceeding `max_bytes` or `rotate_seconds` closes, gzips the current file to a timestamped archive, truncates, and prunes oldest archives beyond `backup_count`.

## Usage

```python
from sys_ring_logger import RotatingLogger

with RotatingLogger("app.log", max_bytes=1000000) as logger:
    logger.info("started", port=3000)
```

CLI flags: `--log PATH`, `--max-bytes`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
