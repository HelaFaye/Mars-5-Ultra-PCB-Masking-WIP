import hashlib
import importlib.util
from pathlib import Path
import socket
import sys
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "mars5_sdcp_upload.py"
spec = importlib.util.spec_from_file_location("mars5_sdcp_upload", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)

def test_file_md5_matches_standard_library(tmp_path):
    path = tmp_path / "fixture.goo"
    path.write_bytes(b"fixture-data")
    assert module.file_md5(path) == hashlib.md5(b"fixture-data").hexdigest()

def test_default_cli_is_local_dry_run_and_opens_no_socket(tmp_path, monkeypatch, capsys):
    path = tmp_path / "fixture.goo"
    path.write_bytes(b"fixture-data")
    def forbidden_socket(*args, **kwargs):
        raise AssertionError("dry-run must not create a network socket")
    monkeypatch.setattr(socket, "socket", forbidden_socket)
    monkeypatch.setattr(sys, "argv", [str(SCRIPT), str(path)])
    module.main()
    output = capsys.readouterr().out
    assert "SAFE LOCAL DRY RUN" in output
    assert "fixture-data" not in output
    assert "no network socket opened" in output.lower()

@pytest.mark.parametrize("flag", ["--upload", "--start", "--watch", "--side2", "--yes"])
def test_live_operations_are_rejected(flag, tmp_path, monkeypatch):
    path = tmp_path / "fixture.goo"
    path.write_bytes(b"fixture-data")
    argv = [str(SCRIPT), str(path), flag, "side2.goo"] if flag == "--side2" else [str(SCRIPT), str(path), flag]
    monkeypatch.setattr(sys, "argv", argv)
    with pytest.raises(SystemExit) as exc:
        module.main()
    assert exc.value.code == 2

@pytest.mark.parametrize(
    "operation, args",
    [
        (module.discover_printer, ()),
        (module.upload_goo_http, ("192.0.2.1", Path("unused.goo"))),
        (module.start_print_ws, ("192.0.2.1", "test", "unused.goo")),
        (module.watch_sdcp_sync, ("192.0.2.1", "resin-pump.local", "test")),
        (module.run_dual_side_flip_cycle, ()),
    ],
)
def test_network_and_dual_side_helpers_fail_closed(operation, args):
    with pytest.raises(RuntimeError, match="disabled"):
        operation(*args)
