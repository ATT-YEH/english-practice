"""新增（或更新）單字到 data/vocab.csv。

用法：
  python scripts/add_word.py "crux" -m "【n】關鍵;癥結 — the crux of the matter" \
      -f "★" -p "1-高：常用但沒練過" -s "AI podcast"

  -f 常用度：★ / 片★ / △ / 片△ / ✗  （會自動展開成完整標籤）
  已存在的字：預設拒絕；加 --update 只覆寫有給的欄位（出題紀錄不動）。
  批次：python scripts/add_word.py --csv new_words.csv
        （欄位：word,meaning,freq,priority,source,pos）
"""
import argparse
import csv
import sys

from lib import FREQ_CHOICES, load_vocab, norm, save_vocab, today

SHORT = {c.split()[0]: c for c in FREQ_CHOICES}


def expand_freq(f):
    f = (f or "").strip()
    return SHORT.get(f, f)


def upsert(vocab, index, rec, update):
    key = norm(rec["word"])
    if key in index:
        if not update:
            return "exists"
        row = vocab[index[key]]
        for k, v in rec.items():
            if v and k != "word":
                row[k] = expand_freq(v) if k == "freq" else v
        return "updated"
    row = dict(word=rec["word"].strip(), meaning=rec.get("meaning", ""),
               freq=expand_freq(rec.get("freq", "")), priority=rec.get("priority", "") or "1-高：常用但沒練過",
               source=rec.get("source", ""), pos=rec.get("pos", ""),
               legacy_asked="0", legacy_correct="0", added=today())
    index[key] = len(vocab)
    vocab.append(row)
    return "added"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("word", nargs="?")
    ap.add_argument("-m", "--meaning", default="")
    ap.add_argument("-f", "--freq", default="")
    ap.add_argument("-p", "--priority", default="")
    ap.add_argument("-s", "--source", default="")
    ap.add_argument("--pos", default="")
    ap.add_argument("--csv", help="批次匯入 csv")
    ap.add_argument("--update", action="store_true")
    a = ap.parse_args()

    vocab = load_vocab()
    index = {norm(v["word"]): i for i, v in enumerate(vocab)}
    if a.csv:
        with open(a.csv, newline="", encoding="utf-8") as fh:
            recs = [r for r in csv.DictReader(fh) if r.get("word")]
    elif a.word:
        recs = [dict(word=a.word, meaning=a.meaning, freq=a.freq, priority=a.priority,
                     source=a.source, pos=a.pos)]
    else:
        sys.exit("要給單字或 --csv")

    result = {"added": [], "updated": [], "exists": []}
    for r in recs:
        result[upsert(vocab, index, r, a.update)].append(r["word"])
    save_vocab(vocab)
    for k, label in [("added", "新增"), ("updated", "更新"), ("exists", "已存在（未改，用 --update 覆寫）")]:
        if result[k]:
            print(f"{label} {len(result[k])}：{', '.join(result[k])}")


if __name__ == "__main__":
    main()
