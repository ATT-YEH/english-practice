"""Shared helpers: load vocab + quiz log, compute per-word stats. Stdlib only."""
import csv
import datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOCAB = ROOT / "data" / "vocab.csv"
LOG = ROOT / "data" / "quiz_log.csv"
GROUPS = ROOT / "data" / "groups.csv"

VOCAB_HEADER = ["word", "meaning", "freq", "priority", "source", "pos",
                "legacy_asked", "legacy_correct", "added"]
LOG_HEADER = ["date", "word", "correct", "mode", "note"]

# freq 標記 -> 權重（越高越該練）。✗ 低頻/生僻 = 0 → 不出題
FREQ_WEIGHT = {"★": 1.0, "片★": 1.0, "△": 0.45, "片△": 0.4, "✗": 0.0}
FREQ_CHOICES = ["★ 5000內(核心)", "片★ 常用片語", "△ 邊緣(5000-8000)", "片△ 少見片語", "✗ 低頻/生僻"]


def freq_key(label):
    label = (label or "").strip()
    for k in ("片★", "片△", "★", "△", "✗"):
        if label.startswith(k):
            return k
    return ""  # 未標記：當作核心但略降權


def norm(word):
    return word.strip().lower()


def today():
    return dt.date.today().isoformat()


def load_vocab():
    with open(VOCAB, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def save_vocab(rows):
    with open(VOCAB, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=VOCAB_HEADER)
        w.writeheader()
        w.writerows(rows)


def load_log():
    if not LOG.exists():
        return []
    with open(LOG, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def append_log(entries):
    new = not LOG.exists()
    with open(LOG, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=LOG_HEADER)
        if new:
            w.writeheader()
        w.writerows(entries)


def load_groups():
    """題組：{group_id: {"name": str, "ladders": [{"ladder","words","focus"}], "words": [...]}}

    同字根、同規則、或互相搶線的字要一起出，不要單獨出（專案出題規則 #3）。
    groups.csv 一列 = 一條階梯；focus 欄寫明「競爭者是誰」，出題時要把它寫進題目。
    """
    if not GROUPS.exists():
        return {}
    out = {}
    with open(GROUPS, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            gid = (r.get("group_id") or "").strip()
            if not gid:
                continue
            g = out.setdefault(gid, {"name": r.get("group_name", "").strip(),
                                     "ladders": [], "words": []})
            words = [w.strip() for w in (r.get("words") or "").split(";") if w.strip()]
            g["ladders"].append({"ladder": (r.get("ladder") or "").strip(),
                                 "words": words,
                                 "focus": (r.get("focus") or "").strip()})
            for w in words:
                if w not in g["words"]:
                    g["words"].append(w)
    return out


def stats():
    """Return {norm(word): dict(row..., asked, correct, acc, last, recent)}."""
    vocab = load_vocab()
    out = {}
    for v in vocab:
        a, c = int(v["legacy_asked"] or 0), int(v["legacy_correct"] or 0)
        out[norm(v["word"])] = dict(v, asked=a, correct=c, last="", recent=[])
    for e in load_log():
        s = out.get(norm(e["word"]))
        if not s:
            continue
        ok = e["correct"].strip() in ("1", "y", "Y", "true", "True")
        s["asked"] += 1
        s["correct"] += ok
        s["recent"].append(ok)
        if e["date"] > s["last"]:
            s["last"] = e["date"]
    for s in out.values():
        s["acc"] = s["correct"] / s["asked"] if s["asked"] else None
    return out
