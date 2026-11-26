from sherpa.coach import give_hint
from sherpa.session import Session, Stage


def make_session(tmp_path, monkeypatch):
    import sherpa.session as sess
    monkeypatch.setattr(sess, "SESSIONS_DIR", tmp_path)
    stage = Stage(
        id="recon", objective="Find the web app", tools=["nmap"],
        technique="port scan", hints=["nudge", "tool", "technique", "near"],
        answer="the answer",
    )
    return Session(room="Box", slug="box", target="10.10.1.1", ip="10.10.1.1",
                   level="beginner", summary="test", stages=[stage])


def test_plain_hint_advances_one_rung_without_llm(tmp_path, monkeypatch):
    s = make_session(tmp_path, monkeypatch)
    h1 = give_hint(s, None, message="")
    assert h1.rung == 1 and h1.text == "nudge" and not h1.used_llm
    h2 = give_hint(s, None, message="hint")
    assert h2.rung == 2 and h2.text == "tool"


def test_ladder_reaches_answer_then_stays(tmp_path, monkeypatch):
    s = make_session(tmp_path, monkeypatch)
    rungs = [give_hint(s, None, message="").text for _ in range(5)]
    assert rungs == ["nudge", "tool", "technique", "near", "the answer"]
    extra = give_hint(s, None, message="")
    assert extra.exhausted and extra.text == "the answer"


def test_progress_persists_across_reload(tmp_path, monkeypatch):
    s = make_session(tmp_path, monkeypatch)
    give_hint(s, None, message="")
    reloaded = Session.load("box")
    assert reloaded.stages[0].revealed == 1


def test_current_stage_moves_to_next_when_exhausted(tmp_path, monkeypatch):
    s = make_session(tmp_path, monkeypatch)
    s.stages.append(Stage(id="privesc", objective="root", tools=[], technique="",
                          hints=["a", "b", "c", "d"], answer="root answer"))
    for _ in range(5):
        give_hint(s, None, message="")
    nxt = give_hint(s, None, message="")
    assert nxt.stage_id == "privesc"


def test_unknown_stage_id_gives_a_clear_error(tmp_path, monkeypatch):
    s = make_session(tmp_path, monkeypatch)
    import pytest
    with pytest.raises(ValueError) as exc:
        give_hint(s, None, message="", stage_id="nope")
    assert "nope" in str(exc.value)
