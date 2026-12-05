"""重新產生 STATS.md（總覽、最弱的字、近 4 週練習量、podcast 週帳）。

用法：python scripts/report.py
"""
import collections
import csv
import datetime as dt

from lib import ROOT, freq_key, load_log, stats


def main():
    st = list(stats().values())
    log = load_log()
    today = dt.date.today()
    core = [s for s in st if freq_key(s["freq"]) in ("★", "片★", "")]
    practiced = [s for s in st if s["asked"]]
    total_a = sum(s["asked"] for s in st)
    total_c = sum(s["correct"] for s in st)

    out = [f"# 英文練習統計\n\n_自動產生於 {today}，請勿手改（跑 `python scripts/report.py`）_\n",
           "## 總覽\n",
           "| 項目 | 數值 |\n|---|---|",
           f"| 單字庫總數 | {len(st)} |",
           f"| 常用字（★/片★/未標） | {len(core)} |",
           f"| 練過的字 | {len(practiced)} |",
           f"| 常用但從沒練過 | {sum(1 for s in core if not s['asked'] and not (s['priority'] or '').startswith('4'))} |",
           f"| 累計出題 / 答對 | {total_a} / {total_c}（{total_c / total_a:.1%}） |" if total_a else "| 累計出題 | 0 |",
           ""]

    weak = sorted([s for s in core if s["asked"] >= 2 and s["acc"] < 0.75],
                  key=lambda s: (s["acc"], -s["asked"]))[:25]
    out += ["## 需要加強（常用字、出題≥2、答對率<75%）\n",
            "| 單字 | 答對率 | 出題 | 最後練習 |\n|---|---|---|---|"]
    out += [f"| {s['word']} | {s['acc']:.0%} | {s['asked']} | {s['last'] or '舊紀錄'} |" for s in weak]

    by_week = collections.defaultdict(lambda: [0, 0])
    for e in log:
        d = dt.date.fromisoformat(e["date"])
        wk = (d - dt.timedelta(days=d.weekday())).isoformat()
        by_week[wk][0] += 1
        by_week[wk][1] += e["correct"] == "1"
    out += ["", "## 每週單字練習（遷移到 GitHub 之後）\n", "| 週一 | 題數 | 答對率 |\n|---|---|---|"]
    for wk in sorted(by_week)[-8:]:
        a, c = by_week[wk]
        out.append(f"| {wk} | {a} | {c / a:.0%} |")
    if not by_week:
        out.append("| — | 0 | — |")

    with open(ROOT / "data" / "podcast_weekly.csv", newline="", encoding="utf-8") as fh:
        pw = list(csv.DictReader(fh))[-6:]
    out += ["", "## Podcast 週帳（最近 6 週）\n",
            "| 週 | 完成天數 | 盲聽自評 | 平均錯誤 | 入庫字數 |\n|---|---|---|---|---|"]
    out += [f"| {r['week_start']} | {r['days_done']} | {r['blind_listen_score']} | {r['avg_errors']} | {r['words_added']} |"
            for r in pw]

    (ROOT / "STATS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("STATS.md 已更新")


if __name__ == "__main__":
    main()
