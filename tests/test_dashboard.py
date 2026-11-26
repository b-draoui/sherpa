from sherpa.dashboard import DomainStat, render_html
from sherpa.session import Session, Stage


def test_render_contains_rooms_and_tree():
    s = Session(room="Blue", slug="blue", target="10.10.1.1", ip="10.10.1.1",
                level="beginner", summary="SMB box",
                stages=[Stage(id="recon", objective="Map services", tools=[],
                              technique="", hints=["a", "b", "c", "d"],
                              answer="x", revealed=5)],
                playbooks=["smb-enumeration"], viewed_playbooks=["smb-enumeration"])
    stats = [DomainStat("network", total=1, referenced=1, practiced=1),
             DomainStat("web", total=3, referenced=0, practiced=0)]
    totals = {"rooms": 1, "stages": 1, "solved": 1, "read": 1, "playbooks": 4}
    out = render_html([s], stats, totals)
    assert "<!DOCTYPE html>" in out
    assert "Blue" in out and "Map services" in out
    assert "network" in out and "web" in out
    assert "practiced" in out and "locked" in out


def test_domain_status_logic():
    assert DomainStat("x", 2, 0, 0).status == "locked"
    assert DomainStat("x", 2, 1, 0).status == "seen"
    assert DomainStat("x", 2, 1, 1).status == "practiced"


def test_html_escapes_room_names():
    s = Session(room="<script>", slug="x", target="t", ip="1.1.1.1",
                level="beginner", summary="", stages=[])
    out = render_html([s], [], {"rooms": 1, "stages": 0, "solved": 0,
                                "read": 0, "playbooks": 0})
    assert "<script>" not in out.split("</style>")[1]
