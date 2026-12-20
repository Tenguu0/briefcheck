"""BriefCheck — analisis deterministik brief hackathon untuk builder phone-only.
Tanpa LLM, tanpa API key, tanpa dependensi. Adapter Fireworks opsional di bawah.
"""
import os, re, json, urllib.request

def _has(text, *patterns):
    return any(re.search(p, text, re.I) for p in patterns)

def analyze(raw):
    text = (raw or "").strip()
    t = text.lower()
    gates = {}

    # entry fee
    if _has(t, r"no entry fee", r"free to enter", r"gratis", r"free entry", r"no fee"):
        gates["entry_fee"] = ("pass", "Gratis / tanpa entry fee")
    elif _has(t, r"entry fee", r"registration fee", r"biaya pendaftaran", r"fee of \$"):
        gates["entry_fee"] = ("fail", "Ada entry fee — aturan Zulfan: skip yang berbayar")
    else:
        gates["entry_fee"] = ("unknown", "Entry fee tidak disebut")

    # mode
    if _has(t, r"in-person only", r"onsite only", r"on-site only", r"tatap muka"):
        gates["mode"] = ("fail", "Offline / in-person only")
    elif _has(t, r"\bonline\b", r"\bremote\b", r"virtual"):
        gates["mode"] = ("pass", "Online / remote")
    else:
        gates["mode"] = ("unknown", "Online/offline tidak disebut")

    # solo / team
    if _has(t, r"solo not allowed", r"teams of \d", r"tim \d", r"must have a team", r"team of \d+ to \d+"):
        # solo allowed overrides if explicitly present
        if _has(t, r"solo (builders|or|allowed|entries)", r"build solo"):
            gates["solo"] = ("pass", "Solo boleh (tim juga boleh)")
        else:
            gates["solo"] = ("fail", "Wajib tim / solo tidak boleh")
    elif _has(t, r"\bsolo\b", r"individual"):
        gates["solo"] = ("pass", "Solo boleh")
    else:
        gates["solo"] = ("unknown", "Solo/tim tidak disebut")

    # audience / country
    if _has(t, r"students only", r"student-only", r"must be enrolled", r"khusus mahasiswa", r"us residents only", r"only open to.*(us|usa|united states)"):
        gates["audience"] = ("fail", "Student-only / negara terbatas — cek eligibility Indonesia")
    elif _has(t, r"worldwide", r"including indonesia", r"open to all", r"global"):
        gates["audience"] = ("pass", "Terbuka global (tetap verifikasi Indonesia di rules final)")
    else:
        gates["audience"] = ("unknown", "Batas negara/peserta tidak disebut — Indonesia belum terkonfirmasi")

    # AI
    if _has(t, r"ai (tools|coding assistants|assistants)? ?(are )?(prohibited|banned|not allowed|dilarang)", r"no ai", r"dilarang.*ai"):
        gates["ai"] = ("fail", "AI dilarang")
    elif _has(t, r"ai coding assistants allowed", r"ai.*allowed", r"ai.*diperbolehkan", r"disclose.*ai"):
        gates["ai"] = ("pass", "AI boleh (disclose bila diminta)")
    else:
        gates["ai"] = ("unknown", "Aturan AI tidak disebut")

    # prize cash vs credits
    has_cash = _has(t, r"\$\s?[\d,]+.*(cash|prize|first|1st|winner)", r"cash prize", r"hadiah tunai", r"\$\d")
    has_credits = _has(t, r"api credits", r"credits only", r"kredit api")
    if has_cash and not (has_credits and not _has(t, r"cash")):
        # credits mentioned as the prize form -> warn even if $ amount present
        if _has(t, r"prize:.*credits", r"\$[\d,]+ in .*credits"):
            gates["prize"] = ("warn", "Hadiah berupa kredit, bukan cash — nilai uang nyata rendah")
        else:
            gates["prize"] = ("pass", "Hadiah cash terdeteksi")
    elif has_credits:
        gates["prize"] = ("warn", "Hadiah kredit saja, bukan cash")
    else:
        gates["prize"] = ("unknown", "Hadiah tidak jelas (cash vs kredit)")

    # submission requirements
    reqs = []
    if _has(t, r"github|repo"): reqs.append("repo GitHub")
    if _has(t, r"demo video|video demo"): reqs.append("demo video")
    if _has(t, r"overview|write-?up"): reqs.append("overview/write-up")
    gates["submit"] = ("pass" if reqs else "unknown",
                       "Syarat submit: " + ", ".join(reqs) if reqs else "Syarat demo/video/repo tidak disebut")

    # deadline
    m = re.search(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{1,2},?\s+20\d{2}(?:\s+\d{1,2}:\d{2}\s*(?:utc|wib|pst)?)?", t)
    m2 = re.search(r"\d{1,2}\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+20\d{2}", t)
    deadline = (m.group(0) if m else m2.group(0) if m2 else "tidak terdeteksi")
    gates["deadline"] = ("pass" if deadline != "tidak terdeteksi" else "unknown",
                         f"Deadline terdeteksi: {deadline}")

    labels = {"entry_fee":"Entry fee","mode":"Online/offline","solo":"Solo/tim",
              "audience":"Negara/peserta","ai":"AI allowed","prize":"Hadiah cash vs kredit",
              "submit":"Demo/video/repo","deadline":"Deadline"}
    points = {"pass": 12.5, "warn": 5, "unknown": 3, "fail": 0}
    score = int(round(sum(points[s] for s, _ in gates.values())))
    if not text:
        score = min(score, 10)
    fails = [k for k,(s,_) in gates.items() if s == "fail"]
    if fails or score < 50:
        verdict = "JANGAN GAS DULU"
    elif score >= 80:
        verdict = "LAYAK DICOBA"
    else:
        verdict = "LAYAK DENGAN CATATAN"

    questions = []
    qmap = {"entry_fee":"Apakah benar gratis, tanpa entry fee/deposit?",
            "mode":"Apakah full online dari Indonesia?",
            "solo":"Apakah solo boleh, atau wajib tim?",
            "audience":"Apakah Indonesia eligible menerima hadiah? Payout lewat apa?",
            "ai":"Apakah AI coding assistant boleh? Wajib disclose?",
            "prize":"Hadiahnya cash atau kredit? Alokasi per track/place berapa?",
            "submit":"Submit wajib apa saja: repo publik, demo video (durasi/bahasa), overview?",
            "deadline":"Deadline persisnya kapan (UTC/WIB) dan submit dibuka kapan?"}
    for k,(s,_) in gates.items():
        if s in ("unknown","warn","fail"):
            questions.append(qmap[k])
    if not text:
        questions = list(qmap.values())

    plan_7d = [
        "Hari 1: Baca rules resmi + brief; putuskan track; register; klaim akses/tool wajib.",
        "Hari 2: Kunci satu masalah untuk satu user spesifik; tulis scope terkecil yang bisa didemo.",
        "Hari 3: Bangun jalur utama end-to-end (input nyata -> hasil), tanpa fitur sampingan.",
        "Hari 4: Tes offline + perbaiki bug jalur utama; siapkan contoh input bawaan.",
        "Hari 5: Repo publik rapi (README cara jalan) + screenshot/bukti proses yang diminta rules.",
        "Hari 6: Rekam demo video (masalah -> demo input nyata -> hasil), cek audio & keterbacaan HP.",
        "Hari 7: Submit lebih awal dari deadline; simpan salinan timestamped + bukti submit.",
    ]
    gates_out = {k: {"label": labels[k], "status": s, "detail": d} for k,(s,d) in gates.items()}
    copy_text = (f"BriefCheck: {verdict} (skor {score}/100)\nDeadline: {deadline}\n" +
                 "\n".join(f"- {labels[k]} [{s}]: {d}" for k,(s,d) in gates.items()) +
                 ("\nBelum terjawab:\n" + "\n".join(f"? {q}" for q in questions) if questions else ""))
    return {"score": score, "verdict": verdict, "gates": gates_out, "deadline": deadline,
            "questions": questions, "plan_7d": plan_7d, "copy_text": copy_text}

def fireworks_enrich(text):
    """Adapter OPSIONAL Fireworks API (OpenAI-compatible). Bukan syarat jalan,
    dan BUKAN bukti Nexus: bukti Nexus = proses build dengan coding agent
    terhubung Nexus (nexus codex/claude) + screenshot dashboard teredaksi."""
    key = os.environ.get("FIREWORKS_API_KEY")
    if not key:
        return None
    body = json.dumps({"model": os.environ.get("FIREWORKS_MODEL", "accounts/fireworks/models/llama-v3p3-70b-instruct"),
                       "messages": [{"role": "user", "content": "Ringkas risiko brief ini dalam 3 bullet:\n" + text[:4000]}]}).encode()
    req = urllib.request.Request("https://api.fireworks.ai/inference/v1/chat/completions",
                                 data=body, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"]
