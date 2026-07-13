# Privacy & Security Boundary Specification
- 版本：v1.0
- 建立日期：2026-07-12

## 隱私與稽核邊界
本系統實施嚴格的敏感性資料隔離與遮蔽，防止機密或個資落入稽核儲存或對外洩露。

### 1. 欄位白名單 (Audit Logs)
*SQLite 稽核日誌中禁止預設保存以下內容*：
- 完整的 Model Prompt (防止 IP 洩露)
- 完整的原始問題與對話 context
- 任何 API key、Authorization header 或 Cookie
- 電子郵件與個人辨識資料 (PII)
- 完整的 HR 原始規章內容

### 2. 遮蔽處理 (Redaction Helper)
`audit/redaction.py` 會在**寫入**與**查詢**兩條路徑共同呼叫以進行多層防護，遮蔽規則包含：
- Bearer 憑證 -> `Bearer [REDACTED]`
- 常見 API 金鑰 (sk-..., AIzaSy...) -> `[API_KEY_REDACTED]`
- Email 信箱 -> `[EMAIL_REDACTED]`
- JSON 欄位遮蔽：`authorization` 與 `cookie` 欄位文字均會被過濾為 `[REDACTED]`。
