# Architecture Specification
- 版本：v1.0
- 建立日期：2026-07-12

## 系統架構
本系統為規格驅動的獨立重寫模組 (specification-driven independent implementation)，包含：

- **API Layer (`api/app.py`)**：FastAPI 提供對外 Web API，整合全域錯誤攔截與 Request ID 綁定。
- **Orchestrator (`workflow/orchestrator.py`)**：核心工作流協調器，安排輸入/輸出過濾、檢索、模型生成及稽核。
- **Policies (`policies/`)**：包含 InputPolicy (輸入防禦與分類) 與 OutputPolicy (輸出密鑰路徑防洩露及 Citation 核對)。
- **Providers (`providers/`)**：定義模型 (ModelProvider) 與知識庫 (KnowledgeProvider) 的抽象介面與 Mock 實作。
- **Audit Trail (`audit/`)**：以 SQLite 紀錄所有工作流狀態轉換，採 Fail-closed 與 Redaction 隱私保護。
- **HITL (`review/`)**：人工審查記憶體佇列，供衝突仲裁與手動決策。
