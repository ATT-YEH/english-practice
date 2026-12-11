# English Practice 英文練習資料庫

把原本分散在三份 Google 試算表（單字練習紀錄、每周英文學習、podcast_weekly_tracker）的資料整合成一個 repo，讓 Claude 可以直接讀、出題、記錄和新增單字，不用再手動貼。

統計總覽 → [STATS.md](STATS.md)

## 怎麼用（跟 Claude 說就好）

- 「出 15 題單字」→ Claude 跑 `pick.py` 挑字、出題、批改、記錄、推上 GitHub
- 「練合約那組」→ Claude 跑 `pick.py --group contract`，整組一起練（同階梯、會互相搶線的字一起出）
- 「幫我加這些單字：...」→ 補好中文解釋、常用度、來源後加進單字庫
- 「今天聽了 BBC 6ME 的 ...，錯誤 ...」→ 記進 podcast 每日明細
- 「這週練得怎樣？」→ 看 STATS.md 和紀錄回答

## 自己跑指令

```bash
python scripts/pick.py -n 15            # 挑今天要練的字
python scripts/pick.py --list-groups    # 看有哪些題組
python scripts/pick.py --group contract # 整組練（印出階梯與搶線點）
python scripts/record.py crux:1 script:0 --mode 中翻英   # 記錄結果
python scripts/add_word.py "crux" -m "【n】關鍵;癥結" -f ★ -s "AI podcast"
python scripts/report.py                # 更新 STATS.md
```

只用 Python 標準函式庫，不用裝套件。

## 出題邏輯

- ✗ 低頻/生僻、4-可略過 → 不出
- △ 邊緣字權重約為核心字的一半
- 沒練過的常用字、答對率低、上次答錯 → 加分
- 連續三次答對 → 減分；今天/昨天剛練過 → 暫緩；超過 21 天沒碰 → 拉回來複習
- **題組**（`data/groups.csv`）：會互相搶線的字一起出。指定 `--group` 時該組的字一律可出，不因邊緣或剛練過被濾掉

## 資料結構

詳見 [CLAUDE.md](CLAUDE.md)。遷移前的出題/答對累計數保留在 `vocab.csv` 的 `legacy_asked` / `legacy_correct`，原始練習紀錄放在 `data/legacy/`。
