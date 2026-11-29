# SCHEMA — Think With Puma (Karpathy LLM Wiki)

本專案採用 Karpathy LLM Wiki 架構，將原始語料（`raw/`）透過結構化提煉沉澱為可維護的知識庫（`wiki/`），再編譯為精簡可攜的思考模型（`dist/THINK_WITH_PUMA.md`），並透過盲測（`eval/`）持續驗證還原度。

---

## 1. 目錄結構

```text
think-with-puma/
├── README.md                  # 專案簡介、免責聲明與使用方式
├── SCHEMA.md                  # 本規範檔（LLM 操作手冊）
├── .gitignore                 # Git 忽略清單
├── urls.txt                   # 待抓取的 YouTube 影片網址清單
├── scripts/
│   └── fetch_yt.py            # YouTube 中繼資料與時間碼逐字稿自動收料腳本
├── raw/                       # 原始語料（唯讀、不可變）
│   ├── youtube/
│   ├── ptt/
│   ├── facebook/
│   └── threads/
├── wiki/                      # LLM 維護的結構化知識庫
│   ├── index.md               # 全站索引
│   ├── log.md                 # 操作與立場異動日誌
│   ├── mental-models.md       # 核心心智模型
│   ├── reasoning-moves.md     # 常用推論招式
│   ├── stances-timeline.md    # 立場演變時間軸
│   └── topics/                # 各主題深度頁面
├── eval/
│   └── blind-tests.md         # 盲測題庫與評測紀錄
└── dist/
    └── THINK_WITH_PUMA.md     # 編譯後的思考系統檔（≤ 400 行）
```

---

## 2. `raw/` 原始語料規範（不可變層）

1. **不可變原則（Immutable）**：`raw/` 底下所有檔案一旦歸檔，嚴禁修改原文內容；任何詮釋、修正或摘要皆只能寫入 `wiki/`。自動收料腳本遇到同名檔案時亦須跳過不覆蓋。
2. **只存文字與連結＋保留時間戳記**：`raw/` 不託管任何影音檔，只存放原片 URL 與含 `[HH:MM:SS](https://youtu.be/<VIDEO_ID>?t=<秒數>)` 時間戳記的逐字稿（或純文字貼文／討論串）。
3. **檔名格式**：統一為 `YYYY-MM-DD-標題.md`（例如 `2026-03-15-談假訊息與認知作戰.md`），依平台放入對應子資料夾（`youtube/`、`ptt/`、`facebook/`、`threads/`）。
4. **必要 Metadata**：每個檔案開頭必須包含 YAML frontmatter，至少具備以下五個欄位（透過 `format` 與 `host_or_channel` 區分個人直播、專訪、質詢等不同脈絡）：

```yaml
---
date: YYYY-MM-DD
source: youtube | ptt | facebook | threads
url: https://...
format: livestream | interview | interpellation | post | thread | article
host_or_channel: 頻道或主持人名稱（例如：個人直播 / 某節目專訪 / 立法院質詢）
---
```

---

## 3. 知識提煉與引用回溯原則（`wiki/` 與 `dist/`）

1. **重心智模型與推論招式，不背金句**：
   - 優先提煉背後的**心智模型**（看待世界的框架、因果假設、風險權衡）與**推論招式**（拆解問題的步驟、反問角度、舉證方式）。
   - 避免收集孤立金句或語錄式摘抄；若引用原話，僅作為佐證思考結構的例子。
2. **原話與改寫嚴格切分**：
   - `wiki/` 與 `dist/` 內容皆屬於 AI 蒸餾改寫，**嚴禁**當作逐字原話引用。
   - 若需引用原話，一律回查 `raw/` 原始檔案，並附上日期與 `[HH:MM:SS]` 時間戳記。
3. **強制來源標註、預計算秒數跳轉連結與情境說明**：
   - `wiki/` 與 `dist/` 中的**每條心智模型、推論招式與立場**，皆必須同時附上：
     1. 來源標記 `[YYYY-MM-DD | 來源]`；
     2. **預計算秒數跳轉連結**（格式：`https://youtu.be/<VIDEO_ID>?t=<秒數>`；文字來源則附原貼文 URL）；
     3. **一句情境說明**（簡述當時在談什麼事件、對象或討論脈絡）。
   - 範例：`[2026-03-15 | 個人直播](https://youtu.be/<VIDEO_ID>?t=412)（情境：談論如何區分系統性資訊操作與偶發謠言）`
   - 未附來源標註、跳轉連結或情境說明的條目視為缺漏，須於 `Lint` 時標出並補齊。

---

## 4. 立場衝突原則（Recency Wins）

當新吸收的語料與既有的 `wiki/` 立場發生衝突時，依 **Recency Wins（最新為準）** 處理：

1. **現行頁面更新**：將 `wiki/topics/`、`wiki/mental-models.md` 或 `wiki/reasoning-moves.md` 中的現行內容更新為最新觀點，並標註新來源 `[YYYY-MM-DD | 來源]`。
2. **保留歷史軌跡**：舊觀點**不可刪除**，必須保留於 `wiki/stances-timeline.md`，並在該條目上明確標註 `[已由 YYYY-MM-DD 更新]`。
3. **同步寫入日誌**：每次立場覆寫或修正，必須同步記錄於 `wiki/log.md`（包含變更日期、主題、舊立場摘要、新立場摘要與來源路徑）。

---

## 5. 操作指令（Operations）

本知識庫支援以下三個標準指令：

### `Ingest`（吸收新語料）
- **輸入**：`raw/` 中新增或尚未處理的檔案。
- **步驟**：
  1. 驗證檔名格式（`YYYY-MM-DD-標題.md`）、不含影音二進位檔，且 frontmatter 含 `date` / `source` / `url` / `format` / `host_or_channel`（影音逐字稿須含 `[HH:MM:SS]` 時間戳記）。
  2. 提煉其中的心智模型（寫入 `wiki/mental-models.md`）、推論招式（寫入 `wiki/reasoning-moves.md`）與主題立場（寫入 `wiki/topics/`），每條皆附 `[YYYY-MM-DD | 來源]`、`https://youtu.be/<VIDEO_ID>?t=<秒數>` 跳轉連結與一句情境說明，並嚴守原話與改寫切分原則。
  3. 比對既有立場：若有衝突，依 **Recency Wins** 更新現行內容，將舊觀點保留至 `wiki/stances-timeline.md` 並加上 `[已由 YYYY-MM-DD 更新]`。
  4. 更新 `wiki/index.md` 與 `wiki/log.md`。

### `Lint`（檢查矛盾與缺漏）
- **輸入**：整個專案目錄。
- **檢查項目**：
  1. **立場一致性**：是否存在未處理的矛盾立場，或未依 Recency Wins 移至 `stances-timeline.md` 的舊觀點。
  2. **引用回溯與原話切分**：`wiki/` 與 `dist/` 的每條模型、招式與立場是否皆附 `[YYYY-MM-DD | 來源]`、預計算秒數跳轉連結（`https://youtu.be/<VIDEO_ID>?t=<秒數>`）與一句情境說明，且未將 `wiki/` 改寫誤當原話引用。
  3. **原始語料合規性**：`raw/` 檔名、metadata（含 `format` 與 `host_or_channel`）及逐字稿 `[HH:MM:SS]` 時間戳記是否齊全。
  4. **索引同步**：`wiki/index.md` 是否涵蓋所有 `wiki/topics/` 與已處理的 `raw/` 檔案，有無孤立頁或斷鏈。
- **輸出**：列出發現的問題清單與修復建議，並將本次檢查結果記錄至 `wiki/log.md`。

### `Compile`（編譯思考系統檔）
- **目標**：將 `wiki/` 中的最新心智模型、推論招式與關鍵立場，編譯為單一檔案 `dist/THINK_WITH_PUMA.md`。
- **約束**：
  1. 嚴格控制在 **≤ 400 行** 以內。
  2. 以「可執行的思考操作指令」為主，保留**引用白名單鐵律**，每條模型、招式與立場皆附預計算秒數跳轉連結（`https://youtu.be/<VIDEO_ID>?t=<秒數>`）與一句情境說明，剔除冗餘敘述與過時立場（僅保留 Recency Wins 後的現行觀點）。
  3. 編譯完成後於 `wiki/log.md` 記錄版本日期、總行數與涵蓋語料範圍。
