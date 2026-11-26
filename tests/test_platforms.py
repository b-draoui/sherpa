import pytest

from sherpa.platforms import PlatformError, _parse_active, htb_active_machine, load_tasks


def test_parse_active_machine():
    m = _parse_active({"info": {"name": "Blue", "ip": "10.10.10.40"}})
    assert m.name == "Blue" and m.ip == "10.10.10.40"


def test_parse_no_active_machine():
    with pytest.raises(PlatformError):
        _parse_active({"info": None})


def test_parse_machine_without_ip_yet():
    with pytest.raises(PlatformError) as exc:
        _parse_active({"info": {"name": "Lame", "ip": None}})
    assert "starting" in str(exc.value).lower() or "ip" in str(exc.value).lower()


def test_htb_requires_token():
    with pytest.raises(PlatformError):
        htb_active_machine("")


def test_load_tasks_missing_file():
    with pytest.raises(PlatformError):
        load_tasks("/no/such/tasks/file.txt")


def test_load_tasks_reads_file(tmp_path):
    f = tmp_path / "tasks.txt"
    f.write_text("Task 1: what port is the web server on?\nTask 2: find the CMS.")
    out = load_tasks(str(f))
    assert "web server" in out and "CMS" in out
