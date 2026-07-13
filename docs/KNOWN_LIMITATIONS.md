# Known Limitations of local mock implementation
- 版本：v1.0
- 建立日期：2026-07-12

## 已知限制與邊界
本專案作為本機參考與架構概念驗證，具備以下重大限制，不得直接用於生產環境：

- **Mock Model Provider 限制**：本系統的模型生成為確定性 Mock，無法代表真實 LLM 之語意理解或推理行為。
- **規則與關鍵字過濾限制**：Input/Output Policy 使用簡單的正則表達式與關鍵字比對，極易發生誤判（False Positive）或漏判（False Negative）。
- **SQLite 單機限制**：稽核使用 Python `sqlite3` 本機資料庫，不支援高併發、分散式鎖定或生產級加密儲存。
- **In-memory Review 佇列限制**：手動審查（HITL）佇列暫存於記憶體中，系統重啟後所有待審查記錄將全數遺失。
- **缺乏身分與權限驗證**：API 缺少驗證（Authentication）與授權（Authorization）機制，無防範未授權存取。
- **未進行安全性加固**：本系統未進行任何防禦阻斷服務攻擊 (DoS) 或其他進階的安全硬化處置。
