# Design & Specification Questions
- 版本：v1.0
- 建立日期：2026-07-12

## 開放問題與決策紀錄
本文件用以記錄開發過程中，任何與架構設計或依賴清單異動相關的提問。

| Question ID | 問題描述 | 影響模組 | 提議解決方案 | 狀態 |
|---|---|---|---|---|
| Q-001 | 是否需引入 `pydantic-settings`？ | `settings.py` | 否，已依決策者指示使用標準 Pydantic BaseModel 搭配 `os.getenv` 取代，避免新增不必要依賴。 | RESOLVED |
