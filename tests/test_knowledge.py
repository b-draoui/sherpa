from sherpa.knowledge import Knowledge, redact


def test_redacts_flags():
    assert "THM{" not in redact("the flag is THM{s0me_fl4g_here}")
    assert "HTB{" not in redact("HTB{another_one}")
    assert "[redacted-flag]" in redact("got root: ROOT{abc}")


def test_redacts_long_hashes():
    h = "5f4dcc3b5aa765d61d8327deb882cf99"
    assert h not in redact(f"the hash was {h} cracked later")
    assert "[redacted-hash]" in redact(f"ntlm {h}")


def test_redacts_credentials():
    out = redact("password: hunter2\npass=letmein")
    assert "hunter2" not in out and "letmein" not in out
    assert "[redacted-cred]" in out


def test_ordinary_prose_survives():
    text = "Enumerate SMB on port 445 and read the open shares."
    assert redact(text) == text


def test_ingest_and_search_roundtrip(tmp_path):
    kb = Knowledge(tmp_path / "kb.db")
    n = kb.ingest("box-writeup",
                  "Start with an nmap scan.\n\nThen enumerate SMB shares on 445.\n\n"
                  "Finally escalate via a SUID binary.")
    assert n >= 1
    hits = kb.search("smb shares enumerate")
    assert hits and any("SMB" in h.text for h in hits)
    assert hits[0].source == "box-writeup"
    kb.close()


def test_search_redacts_before_storing(tmp_path):
    kb = Knowledge(tmp_path / "kb.db")
    kb.ingest("leaky", "The admin password: supersecret opens everything.")
    hits = kb.search("admin password opens")
    assert hits and "supersecret" not in hits[0].text
    kb.close()
