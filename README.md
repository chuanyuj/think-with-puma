# Think with PUMA

本專案採用 Karpathy LLM Wiki 架構，整理公開場合的影音逐字稿與文字語料，提煉其中的心智模型（Mental Models）與推論招式（Reasoning Moves），並編譯為精簡可攜的思考框架檔 `dist/THINK_WITH_PUMA.md`。

## 免責聲明

- **非官方專案／非本人立場**：本專案為獨立整理與研究實驗，與沈伯洋（Puma）本人及其團隊無關，**不代表沈伯洋本人之官方立場或言論**。
- **AI 蒸餾改寫**：`wiki/` 與 `dist/` 內的文字皆為 AI 歸納改寫之思考框架，**嚴禁當作逐字原話引用**；如需查證或引用原話，請回查 `raw/` 中附有原始連結與 `[HH:MM:SS]` 時間戳記的逐字稿或原始貼文。

## 使用方式

一般使用者不需要安裝任何工具，直接打開 [`dist/THINK_WITH_PUMA.md`](dist/THINK_WITH_PUMA.md)，複製全文並貼到任意 AI 對話視窗（如 Gemini、ChatGPT、Claude 等）作為開場指令或系統提示詞，即可開始互動討論。

若要維護或擴充知識庫，請參考 [`SCHEMA.md`](SCHEMA.md) 中的 `Ingest`、`Lint`、`Compile` 操作規範。
