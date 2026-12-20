import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from briefcheck import analyze

GOOD = """Online hackathon, free to enter, no entry fee. Solo or teams up to 5.
Open worldwide including Indonesia. AI coding assistants allowed, disclose use.
Build Dec 14-20, submit by Dec 21, 2026 07:59 UTC. Public GitHub repo and demo video required.
Prizes: $11,000 cash for first place."""

BAD = """In-person only in Berlin. Entry fee $50. Students only, must be enrolled.
Teams of 3-5, solo not allowed. AI tools are prohibited. Prize: $500 in API credits.
Submit a demo video by Jan 10, 2027."""

def test_good_brief_passes_gates():
    r = analyze(GOOD)
    assert r["gates"]["entry_fee"]["status"] == "pass"
    assert r["gates"]["mode"]["status"] == "pass"
    assert r["gates"]["solo"]["status"] == "pass"
    assert r["gates"]["ai"]["status"] == "pass"
    assert r["gates"]["prize"]["status"] == "pass"
    assert "2026" in r["deadline"]
    assert r["score"] >= 70
    assert r["verdict"] in ("LAYAK DICOBA", "LAYAK DENGAN CATATAN")
    assert len(r["plan_7d"]) == 7

def test_bad_brief_flags_blockers():
    r = analyze(BAD)
    assert r["gates"]["entry_fee"]["status"] == "fail"
    assert r["gates"]["mode"]["status"] == "fail"
    assert r["gates"]["solo"]["status"] == "fail"
    assert r["gates"]["ai"]["status"] == "fail"
    assert r["gates"]["audience"]["status"] == "fail"
    assert r["gates"]["prize"]["status"] == "warn"  # credits only
    assert r["score"] < 50
    assert r["verdict"] == "JANGAN GAS DULU"

def test_empty_and_ambiguous():
    r = analyze("")
    assert r["score"] <= 20
    assert len(r["questions"]) >= 5
    r2 = analyze("Build something cool. Prizes soon.")
    assert r2["gates"]["entry_fee"]["status"] == "unknown"
    assert r2["deadline"] == "tidak terdeteksi"
    assert len(r2["questions"]) >= 4

def test_copy_text_contains_verdict_and_score():
    r = analyze(GOOD)
    assert r["verdict"] in r["copy_text"]
    assert str(r["score"]) in r["copy_text"]
