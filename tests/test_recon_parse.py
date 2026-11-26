from sherpa.recon import ReconResult, _parse_nmap_xml
from sherpa.utils import extract_json, slugify

NMAP_XML = """<?xml version="1.0"?>
<nmaprun>
  <host>
    <ports>
      <port protocol="tcp" portid="22">
        <state state="open"/>
        <service name="ssh" product="OpenSSH" version="8.2p1"/>
      </port>
      <port protocol="tcp" portid="80">
        <state state="open"/>
        <service name="http" product="Apache httpd" version="2.4.41"/>
      </port>
      <port protocol="tcp" portid="81">
        <state state="closed"/>
        <service name="hosts2-ns"/>
      </port>
    </ports>
  </host>
</nmaprun>"""


def test_parse_only_open_ports():
    res = ReconResult(target="t", ip="10.0.0.1")
    _parse_nmap_xml(NMAP_XML, res)
    ports = [s.port for s in res.services]
    assert ports == [22, 80]
    assert res.services[1].product == "Apache httpd"


def test_bad_xml_is_captured_not_raised():
    res = ReconResult(target="t", ip="10.0.0.1")
    _parse_nmap_xml("not xml at all", res)
    assert res.services == []
    assert any("parse" in e.lower() for e in res.errors)


def test_extract_json_from_fenced_block():
    reply = 'Here is the map:\n```json\n{"summary": "web box", "stages": []}\n```'
    data = extract_json(reply)
    assert data["summary"] == "web box"


def test_extract_json_from_bare_object_with_prose():
    reply = 'Sure! {"a": 1, "b": {"c": 2}} hope that helps'
    assert extract_json(reply) == {"a": 1, "b": {"c": 2}}


def test_slugify():
    assert slugify("TryHackMe: Blue!") == "tryhackme-blue"
    assert slugify("   ") == "room"
