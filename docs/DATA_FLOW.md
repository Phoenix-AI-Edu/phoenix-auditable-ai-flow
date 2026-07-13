# Data Flow Specification
- 版本：v1.0
- 建立日期：2026-07-12

## 資料流與狀態轉換
```mermaid
graph TD
    A[Request Received] -->|Save Audit RECEIVED| B(Input Policy Check)
    B -->|Blocked| C[INPUT_BLOCKED]
    B -->|Allowed| D(Knowledge Retrieval)
    D -->|Conflict Found| E[REVIEW_REQUIRED]
    D -->|Success| F[KNOWLEDGE_RETRIEVED]
    F -->|Mock Generation| G[MODEL_COMPLETED]
    G -->|Output Policy Check| H(Validation)
    H -->|Block - Require Review| E
    H -->|Block - Fail| I[FAILED]
    H -->|Allowed| J[OUTPUT_APPROVED]
    J -->|Save Audit APPROVED| K[Workflow Response]
```

### 錯誤與失敗處理 (Fail-Closed)
- **Database 失敗**：任何 SQLite 稽核儲存失敗將中斷工作流，拋出異常並回傳 `SYSTEM_ERROR`，拒絕處理以防遺失稽核紀錄。
- **Exception 處理**：全域 FastAPI 例外處理器將遮蔽所有 Traceback、本機檔案路徑與內部錯誤，僅回傳安全且遮蔽的 JSON 錯誤格式。
