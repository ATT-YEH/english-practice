"""挑今天要練的字。

規則（對應專案指示）：
- 只出「常用」的字：★核心 / 片★常用片語 為主，△邊緣降權，✗低頻/生僻 與 4-可略過 不出。
- 重要但答對率低、或出題次數少的字優先。
- 最近剛練過的字暫緩（間隔複習），久沒碰且已穩定的字偶爾抽回來複習。

用法：
  python scripts/pick.py            # 預設 15 題
  python scripts/pick.py -n 20 --seed 1
  python scripts/pick.py --source BBC   # 只從某來源挑
  python scripts/pick.py --json     # 給程式/Claude 用
"""
import argparse
import datetime as dt
import json
import random

from lib import FREQ_WEIGHT, freq_key, stats


def score(s, today):
    fk = freq_key(s["freq"])
    fw = FREQ_WEIGHT.get(fk, 0.8)
    prio = (s["priority"] or "").strip()
    if fw == 0 or prio.startswith("4"):
        return 0.0, "skip"

    asked, acc = s["asked"], s["acc"]
    days = (today - dt.date.fromisoformat(s["last"])).days if s["last"] else None

    if asked == 0:
        base, why = 2.2, "沒練過"
    else:
        # 答對率越低越高；出題少的不確定性加分
        base = (1 - acc) * 3 + 1.2 / (asked ** 0.5)
        why = f"答對率 {acc:.0%}（{s['correct']}/{asked}）"
        recent = s["recent"][-3:]
        if recent and not recent[-1]:
            base += 1.0
            why += "，上次答錯"
        elif len(recent) == 3 and all(recent):
            base *= 0.5  # 連三對：穩定

    if prio.startswith("1"):
        base += 0.6
    elif prio.startswith("3"):
        base *= 0.6

    # 間隔：今天/昨天練過就先放著，太久沒碰回升
    if days is not None:
        if days <= 1:
            base *= 0.15
        elif days <= 3:
            base *= 0.6
        elif days >= 21:
            base += 0.5
            why += f"，{days} 天沒碰"

    return base * fw, why


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=15)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--source", help="只挑 source 欄含此字串的單字")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    today = dt.date.today()
    pool = []
    for s in stats().values():
        if args.source and args.source.lower() not in (s["source"] or "").lower():
            continue
        sc, why = score(s, today)
        if sc > 0:
            pool.append((sc, why, s))

    # 加權抽樣（不重複），高分較容易被抽到但保留隨機性
    picked = []
    pool = [(sc * rng.uniform(0.7, 1.3), why, s) for sc, why, s in pool]
    pool.sort(key=lambda x: -x[0])
    picked = pool[: args.n]

    if args.json:
        print(json.dumps([{"word": s["word"], "meaning": s["meaning"], "freq": s["freq"],
                           "why": why, "source": s["source"]} for _, why, s in picked],
                         ensure_ascii=False, indent=1))
        return
    print(f"今日練習 {len(picked)} 字（{today}）\n")
    print("| # | 單字 | 為什麼選 | 來源 |\n|---|---|---|---|")
    for i, (_, why, s) in enumerate(picked, 1):
        print(f"| {i} | {s['word']} | {why} | {s['source']} |")


if __name__ == "__main__":
    main()
