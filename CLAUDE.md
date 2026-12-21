# 給 Claude 的工作說明

這個 repo 是使用者的英文練習資料庫（取代原本的 Google 試算表）。使用者母語是繁體中文、住在澳洲，在練 podcast 聽寫、PTE 題型和單字。**回覆一律用繁體中文。**

## 核心原則（使用者指定）

1. 選**舊詞**練習為主，以**日常是否常出現**為考量；不要一直出生僻單字。
2. **重要單字**但**出題次數少或答對率低**的優先出題。
3. `✗ 低頻/生僻` 和 `4-可略過` 的字不要主動出題。
4. **入庫以 5000 字內常用字/常用片語為主**。生僻字使用者問了可以解釋，但**不要加入單字庫**；△ 邊緣字只有在工作或時事情境高頻時才入庫。
5. **題組優先於單字。** 有階梯關係、同字根、同規則、或互相搶線的字**一起出，不要單獨出**。新學的字若跟庫裡既有的字有關聯，直接併入既有題組。

`scripts/pick.py` 已經把這些規則寫進評分，出題時以它的結果為準。

## 資料檔

| 檔案 | 內容 | 誰改 |
|---|---|---|
| `data/vocab.csv` | 單字庫（字、中文解釋、常用度、優先度、來源、遷移前累計出題/答對） | `add_word.py` |
| `data/groups.csv` | 題組（一列＝一條階梯：group_id, group_name, ladder, words, focus） | 直接編輯 |
| `data/quiz_log.csv` | 每一題的作答紀錄（日期、字、對錯、題型、備註） | `record.py` |
| `data/podcast_daily.csv` | podcast 每日明細（集數、盲聽自評、錯誤分類、筆記、復聽日） | 直接加一列 |
| `data/podcast_weekly.csv` | podcast 週總帳 | 每週加一列 |
| `data/pte_log.csv` | PTE 題型練習回合 | 直接加一列 |
| `data/speaking_log.csv` | 口語練習（流暢度/文法/詞彙/待修正句） | 直接加一列 |
| `data/exit_tracker.csv` | 出庫字追蹤（弱字練到會之後造句「出庫」） | 直接加一列 |
| `data/legacy/` | 原試算表的原始練習紀錄，只供參考，**不要改、不要重複計入** | — |
| `STATS.md` | 自動產生的統計，用 `report.py` 重建，不要手改 | `report.py` |

單字的總出題數 = `legacy_asked` + `quiz_log.csv` 中該字的列數（答對同理）。

## 常見流程

### 「出題 / 練單字」
1. `python scripts/pick.py -n 15`（使用者有指定數量或來源就加 `-n`、`--source`）。
2. 用這些字出題：題型輪替（中翻英、情境填空、用該字造句、辨析易混字、詞性變化），**一次出一批、不要先給答案**。依 `meaning` 欄的用法與 ⚠️ 提示出題，特別考搭配詞與介系詞。
3. 使用者作答後逐題批改，指出錯在哪（拼字 / 搭配 / 詞性 / 語意），再記錄：
   `python scripts/record.py clinical:1 script:0:拼成scirpt --mode 情境填空`
4. `python scripts/report.py`，然後 commit + push（見下）。

### 「練合約字 / 練某個主題」→ 題組出題
1. `python scripts/pick.py --list-groups` 看有哪些題組。
2. `python scripts/pick.py --group contract -n 8`：會先印出該題組的**階梯結構**與每條階梯的 `focus`（搶線點），再挑出今天要練的字。
3. **出題時一定要把 `focus` 裡的競爭者明白寫進題目**，不要假裝它不存在 —— 使用者最大的錯誤群是「近似字對撞」（harness/harassment、charge with/accuse of），把對手挑明才有效。
4. 批改、`record.py` 記錄、`report.py`、commit push，跟一般出題一樣。

目前題組（也可跑 `--list-groups` 看最新）：`contract`（合約條款 29 字）、`world-news`（國際衝突與外交 25 字）、`economy`（央行財經 22 字）、`media-spin`（輿論操作 16 字）、`legal-ladder`（法律四階 9 字）、`verb-to-noun`（同字根詞性 5 字）、`stress-shift`（名動同形的重音 4 字）。
新增題組就在 `data/groups.csv` 加列，不用改程式；`words` 欄用 `;` 分隔，字必須已在 vocab.csv（沒入庫的會標「(未入庫)」）。

### 「新增單字」（使用者貼字、或從 podcast/新聞內容挑字）
- 先查是否已存在（`grep -i` vocab.csv）。已存在就告訴使用者，必要時 `--update` 補充解釋。
- 新字用 `add_word.py`，`meaning` 沿用既有格式：
  `【詞性】1. 義項 — 例句/搭配 ⚠️易錯提醒 【詞性變化】v. ... / n. ... / adj. ...`
- 一定要標 `-f` 常用度（★ / 片★ / △ / 片△ / ✗）與 `-s` 來源；優先度預設「1-高：常用但沒練過」，生僻字給「4-可略過：低頻」。
- 多個字時先寫成 csv 再 `add_word.py --csv 檔名.csv`，之後刪掉暫存檔。

### podcast 每日 / 每週紀錄
- 每日：在 `podcast_daily.csv` 加一列（日期 YYYY-MM-DD）。筆記欄沿用原本的簡潔風格，用 `;` 分隔重點。
- 每週一：彙總上週加到 `podcast_weekly.csv`。

### 提交
每次有改資料都要：
```bash
python scripts/report.py
git add -A && git commit -m "<日期> <做了什麼>，例：2026-12-05 練習15字 答對11" && git push
```

## 注意
- CSV 用 UTF-8、逗號分隔；有換行或逗號的欄位必須加引號——用腳本或 Python csv 模組寫，不要手動拼字串。
- 不要刪除或重排 vocab.csv 既有的列（git diff 才看得清楚）。
