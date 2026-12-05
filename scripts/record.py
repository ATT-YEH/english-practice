"""記錄答題結果到 data/quiz_log.csv。

用法：
  python scripts/record.py clinical:1 script:0 "sort of:1"
  python scripts/record.py clinical:1 script:0 --mode 情境造句 --date 2026-12-05
  python scripts/record.py "script:0:拼成 scirpt"      # 第三段是備註

1 = 答對, 0 = 答錯。不在單字庫的字會報錯（先用 add_word.py 加）。
"""
import argparse
import sys

from lib import append_log, norm, stats, today


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("items", nargs="+", help="word:1 或 word:0[:備註]")
    ap.add_argument("--mode", default="", help="題型，例：中翻英/英翻中/情境造句/拼寫/聽寫")
    ap.add_argument("--date", default=today())
    args = ap.parse_args()

    known = stats()
    entries, unknown = [], []
    for it in args.items:
        parts = it.rsplit(":", 2) if it.count(":") >= 2 else it.rsplit(":", 1)
        if len(parts) == 3 and parts[1] in ("0", "1"):
            word, res, note = parts
        elif len(parts) == 2 and parts[1] in ("0", "1"):
            (word, res), note = parts, ""
        else:
            sys.exit(f"格式錯誤：{it}（要 word:1 或 word:0）")
        if norm(word) not in known:
            unknown.append(word)
            continue
        entries.append(dict(date=args.date, word=known[norm(word)]["word"], correct=res,
                            mode=args.mode, note=note))
    if unknown:
        sys.exit(f"單字庫沒有：{', '.join(unknown)}；先用 scripts/add_word.py 加入，什麼都沒寫入。")
    append_log(entries)
    ok = sum(e["correct"] == "1" for e in entries)
    print(f"已記錄 {len(entries)} 題，答對 {ok}（{ok / len(entries):.0%}）")


if __name__ == "__main__":
    main()
