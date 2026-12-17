import gzip
import json

from sys_ring_logger import RotatingLogger
from sys_ring_logger.cli import main


def test_rotation_gzip_and_retention(tmp_path):
    log_path = tmp_path / "app.log"
    with RotatingLogger(log_path, max_bytes=120, backup_count=5) as logger:
        for i in range(12):
            logger.info(f"message number {i}", index=i)
        archives = logger.archives()
    assert archives
    assert len(archives) <= 5
    contents = ""
    for name in archives:
        with gzip.open(tmp_path / name, "rt", encoding="utf-8") as handle:
            contents += handle.read()
    assert "message number" in contents


def test_json_lines(tmp_path):
    log_path = tmp_path / "app.log"
    with RotatingLogger(log_path) as logger:
        logger.warn("careful", code=7)
    entry = json.loads(log_path.read_text().strip())
    assert entry["level"] == "WARN"
    assert entry["code"] == 7


def test_cli(tmp_path, capsys):
    log = str(tmp_path / "cli.log")
    assert main(["--log", log, "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["archives"]
