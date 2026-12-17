"""Size- and time-rotating structured log writer with gzip archival and retention."""

from __future__ import annotations

import gzip
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path


class RotatingLogger:
    def __init__(
        self,
        path,
        max_bytes=1000000,
        backup_count=3,
        gzip_archive=True,
        rotate_seconds=None,
        clock=None,
    ):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.max_bytes = int(max_bytes)
        self.backup_count = int(backup_count)
        self.gzip_archive = bool(gzip_archive)
        self.rotate_seconds = rotate_seconds
        self._clock = clock or (lambda: datetime.now(UTC))
        self._created = self._clock()
        self._file = open(self.path, "a", encoding="utf-8")  # noqa: SIM115 - kept open for appends

    def close(self):
        if self._file and not self._file.closed:
            self._file.flush()
            self._file.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def _should_rotate(self, incoming_bytes):
        if self.path.exists() and self.path.stat().st_size + incoming_bytes > self.max_bytes:
            return True
        return bool(
            self.rotate_seconds is not None
            and (self._clock() - self._created).total_seconds() >= float(self.rotate_seconds)
        )

    def _rotate(self):
        self._file.flush()
        self._file.close()
        suffix = self._clock().strftime("%Y%m%d%H%M%S-%f")
        if self.gzip_archive:
            dest = self.path.with_name(f"{self.path.name}.{suffix}.gz")
            with open(self.path, "rb") as src, gzip.open(dest, "wb") as dst:
                shutil.copyfileobj(src, dst)
        else:
            dest = self.path.with_name(f"{self.path.name}.{suffix}")
            shutil.copyfile(self.path, dest)
        self.path.write_bytes(b"")
        self._file = open(self.path, "a", encoding="utf-8")  # noqa: SIM115 - kept open for appends
        self._created = self._clock()
        self._enforce_retention()

    def _enforce_retention(self):
        pattern = f"{self.path.name}.*.gz" if self.gzip_archive else f"{self.path.name}.*"
        archives = sorted(self.path.parent.glob(pattern), key=lambda p: p.stat().st_mtime)
        while len(archives) > self.backup_count:
            archives.pop(0).unlink(missing_ok=True)

    def log(self, level, message, **fields):
        entry = {
            "timestamp": self._clock().isoformat(),
            "level": str(level).upper(),
            "message": str(message),
            **fields,
        }
        line = json.dumps(entry) + "\n"
        data = line.encode("utf-8")
        if self._should_rotate(len(data)):
            self._rotate()
        self._file.write(line)
        self._file.flush()

    def info(self, message, **fields):
        self.log("INFO", message, **fields)

    def warn(self, message, **fields):
        self.log("WARN", message, **fields)

    def error(self, message, **fields):
        self.log("ERROR", message, **fields)

    def archives(self):
        pattern = f"{self.path.name}.*.gz" if self.gzip_archive else f"{self.path.name}.*"
        return sorted(p.name for p in self.path.parent.glob(pattern))
