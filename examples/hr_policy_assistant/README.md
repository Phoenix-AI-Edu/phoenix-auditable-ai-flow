# HR Policy Assistant Example
- 建立日期：2026-07-12

本目錄包含 Northstar Paperworks Lab 的合成 HR 規章範例文件，以及相關執行示範說明。

## 範例文件清單
1. `DOC-001.md`：出勤與遠距辦公規章
2. `DOC-002.md`：差旅與報銷規章
3. `DOC-003.md`：緊急墊款例外規章
4. `DOC-004.md`：已過期的舊版差旅規章 (用以測試時間過期過濾)

## 啟動示範服務
您可以在專案根目錄下以開發模式安裝套件，並啟動 FastAPI：
```bash
pip install -e .
uvicorn phoenix_auditable_ai_flow.api.app:app --reload --port 8000
```
服務啟動後，可使用 POST `/v1/questions` 測試合成文件檢索問答與決策流程。
