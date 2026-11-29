# Wiki Log

> 記錄每次 `Ingest`、`Lint`、`Compile` 及立場更新（Recency Wins）的異動紀錄。

| 日期 | 操作類型 | 涉及檔案 / 主題 | 變更摘要 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| 2026-11-29 | Ingest (Batch 1) | `mental-models.md`、`reasoning-moves.md`、`stances-timeline.md`、`index.md`、`topics/cognitive-warfare-and-platforms.md`、`topics/civil-defense-and-osint.md`、`topics/parliament-reform-and-constitution.md` | 完成 2022–2024 基準線 3 支人工字幕語料吸收：新增 9 個心智模型（MM-01~MM-09）、8 個推論招式（RM-01~RM-08）、3 份主題頁與 5 項基準立場；全部條目均附預計算秒數跳轉連結與情境說明，無立場衝突。 | `raw/youtube/2022-12-26-*`（OFmUeE9T6c8）、`raw/youtube/2023-12-19-*`（eiBJmdjTOwU）、`raw/youtube/2024-06-08-*`（hDPD4fYKOvI） |
| 2026-11-29 | Ingest (Batch 2 & 3) | `mental-models.md`、`reasoning-moves.md`、`stances-timeline.md`、`index.md`、`topics/taipei-municipal-governance.md`、`topics/political-communication-and-values.md`、`topics/cognitive-warfare-and-platforms.md`、`topics/civil-defense-and-osint.md`、`topics/parliament-reform-and-constitution.md` | 完成 2026/09–11 共 8 支語料吸收並收斂全庫：心智模型由 9 條深化／擴充為 15 條（MM-01~MM-15），推論招式收斂為 11 條（RM-01~RM-11）；新增「首都市政治理」與「政治溝通與破圈」2 份主題頁並更新原有 3 份主題頁；依 Recency Wins 記錄雙城論壇、地方民防職權切分、面對跨境鎮壓態度、側翼與出征守則、選戰勝選論述等 5 項跨期立場演變。 | `ULWIruQR-Lc`、`awX7tVlEWxU`、`G2P3S-4Dmkw`、`vPuFVXknL1w`、`6AoycCr8UiY`、`nyVWWcKaiIk`、`T7usX7Lw_wQ`、`AxVFI_ylxKg` |
| 2026-11-29 | Lint & Compile (v1.0) | `wiki/` 全庫（10 檔）、`dist/THINK_WITH_PUMA.md` | 完成全庫 Lint 與 v1.0 編譯：核對 `wiki/`（184 筆 / 150 個不重複連結）與 `dist/THINK_WITH_PUMA.md`（84 筆 / 82 個不重複連結）共 268 筆跳轉連結全數存在於 `raw/youtube/`（無效連結 0 筆）；`wiki/index.md` 與磁碟檔案 100% 一致；`dist/THINK_WITH_PUMA.md` 補入首次貼上互動提示，最終共 162 行（符合 ≤ 400 行上限）。 | 全庫 11 支 `raw/youtube/*.md`（1,046 個原始時間碼基準） |
| 2026-11-29 | Ingest, Lint & Compile (v1.2) | `mental-models.md`、`reasoning-moves.md`、`stances-timeline.md`、`index.md`、`dist/THINK_WITH_PUMA.md` | 增量吸收 3 支 whisper-cli 轉錄語料（全庫達 14 支）：深化既有 MM-03/04/06/07/09/12/13/14/15 與 RM-01/11（不膨脹條目數），新增「財政紀律與打詐司法邊界」「跨黨派市政延續」2 項立場（共 13 項），並編譯 v1.2 自然口語對談版。 | `RRjr8a2B4Mc`、`tG4puJVsKN8`、`TMHMMzTQ324` |
