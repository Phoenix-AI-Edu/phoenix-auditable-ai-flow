# Phoenix Auditable AI Workflow

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-v0.1.0_Release_Candidate-orange.svg)](#重要聲明-mandatory-disclaimers)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](pyproject.toml)

---

## 把企業規章、證據與人工判定，整理成可追蹤的診斷流程

**Phoenix Auditable AI Workflow** 是由 **Phoenix AI** 建立的開源參考骨架，示範企業如何在 AI 工作流中保留政策檢查、證據引用、人工覆核與稽核軌跡。

它適合正在評估下列問題的企業主管、顧問團隊與工程團隊：

- AI 回答缺乏依據時，能否拒答或轉交人工判定？
- 多份規章互相衝突時，能否保留處理責任與決策紀錄？
- 導入 AI 後，能否向管理層說明「誰根據什麼證據做了什麼決定」？

> **想把這套參考架構轉成企業可執行的診斷 Pilot？**  
> [預約 Phoenix AI 企業診斷與 Demo](https://phoenix-ai-edu.github.io/enterprise-ai-talent-framework/contact.html?utm_source=github&utm_medium=readme&utm_campaign=phoenix_auditable_ai_flow&utm_content=readme_top)

本專案不是 SaaS，也不是自主 AI 顧問。公開版本用來證明方法與工程能力；企業問題定義、政策建模、生產導入及成果交付由 Phoenix 顧問帶領完成。

---

## 🏢 Built by Phoenix AI

我們將企業 AI 治理需求具體落實為可執行、可測試的工作流骨架：
- **Policy-as-code**：將組織政策實體化為執行期間之雙層安全過濾。
- **Audit Trail**：以 SQLite 示範 Fail-closed 審計追溯，保留工作流事件與人工判定軌跡；公開版不宣稱具備防竄改能力。
- **Human-in-the-loop (HITL)**：當偵測到政策衝突時，自動掛起並通知人工覆核。
- **Redaction**：敏感數據（PII）自動遮蔽與例外路徑堆疊防護。
- **高標準工程驗證**：隨附 59 項安全、整合與單元測試，並通過 CycloneDX 雙軌 SBOM 供應鏈校驗。

### 開源版本與 Phoenix 付費服務的邊界

| 開源參考版 | Phoenix 企業服務 |
|---|---|
| 本機、Mock-first 工作流骨架 | 企業問題診斷與流程盤點 |
| 合成 HR 規章與示範測試 | 客戶政策建模與去識別資料準備 |
| 基礎 Policy、Audit、HITL 示範 | 生產架構、SSO/RBAC、資料治理與整合規劃 |
| 社群 Bug 與文件回報 | 顧問帶領 Pilot、培訓、導入與維護 |
| 無 SLA、無生產保證 | 依合約界定的交付成果、支援與責任 |

完整說明請參閱 [Enterprise Services](ENTERPRISE.md)。

---

## 💼 商業服務與諮詢入口 (Enterprise Services CTA)

> [!TIP]
> **將可稽核的 AI 工作流導入您的企業**
> 
> Phoenix AI 提供以下專業的顧問諮詢、培訓與導入服務，協助企業將此參考設計整合至您的生產系統：
> 1. **AI 治理評估與風險診斷 (AI Governance Audit & Risk Diagnostics)**
> 2. **企業主管與工程團隊內訓 (Corporate AI Governance Training)**
> 3. **治理導向 AI 概念驗證與客製化架構導入 (PoC & Governance-conscious Architecture Integration)**
>
> 歡迎透過以下管道聯絡我們的專家顧問團隊：
> - 🌐 **[Phoenix 官方服務頁面](https://phoenix-ai-edu.github.io/enterprise-ai-talent-framework/)**
> - ✉️ **[線上預約 Demo 與諮詢表單](https://phoenix-ai-edu.github.io/enterprise-ai-talent-framework/contact.html?utm_source=github&utm_medium=readme&utm_campaign=phoenix_auditable_ai_flow&utm_content=enterprise_services)**
> 
> *(註：本專案為技術骨架；Phoenix 不透過本專案收集投資偏好，亦不提供有價證券分析與投資推介意見。)*

---

## ⚠️ 重要聲明 (Mandatory Disclaimers)

> [!IMPORTANT]
> 1. **非生產就緒 (Not Production Ready)**：本專案僅供作為本機參考與架構概念驗證，尚未整合生產級安全認證與加密日誌鏈，不適合直接部署於生產環境。
> 2. **Mock-first 虛擬架構**：本系統預設不連接任何外部大型語言模型 (LLM) 或公開 API，100% 離線運作，資料流均使用合成資料 (Northstar Paperworks Lab) 進行模擬。
> 3. **非金融/非投顧 (No Financial Services)**：本專案內容僅包含虛構 HR 規章（如出差、差勤政策），不包含任何金融數據、個股分析、買賣建議或投資組合配置，不提供任何特許金融投資顧問服務。
> 4. **商標不授權**：本軟體之 Apache-2.0 授權並不授予任何人使用本公司商標、Logo 或 "Phoenix AI" 品牌識別之權利。詳細規範請參閱 [TRADEMARKS.md](TRADEMARKS.md)。

---

## 📐 系統架構圖 (System Architecture)

以下為本專案的核心資料流與人機協作 (HITL) 架構：

```mermaid
graph TD
    User([使用者 API 請求]) --> Orchestrator[Workflow Orchestrator]
    Orchestrator --> PolicyEngine{Policy Enforcement<br>雙層安全過濾}
    
    %% Policy Paths
    PolicyEngine -- 正常 (Auto Pass) --> Redactor[Redactor 隱私遮蔽]
    PolicyEngine -- 衝突 (Conflict) --> HITL[HITL 掛起等待覆核]
    
    %% HITL Path
    HITL --> HumanReview{人工作業員審查}
    HumanReview -- 核准 /approve --> Redactor
    HumanReview -- 駁回 /reject --> Shield[Fail-Closed 攔截回應]
    
    %% Final output and Audit
    Redactor --> Response([API 安全回應])
    Redactor --> AuditLogger[(SQLite 審計資料庫)]
    Shield --> AuditLogger
    
    style AuditLogger fill:#f9f,stroke:#333,stroke-width:2px
    style HITL fill:#ff9,stroke:#333,stroke-width:2px
```

---

## 🚀 快速上手：建置與人機協作操作指南

### 1. 建立虛擬環境與安裝依賴 (依據正式鎖定檔)

本專案提供嚴格的相依套件鎖定檔案。建置時請確保您的 `pip` 版本已升級至安全性版本（`pip>=26.1.2`）：

```powershell
# A. 建立乾淨虛擬環境
python -m venv .venv

# B. 升級 pip 至安全性版本
.\.venv\Scripts\python.exe -m pip install --upgrade pip

# C. 安裝鎖定依賴
# [Runtime 環境建置]
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
# [Dev / 測試環境建置]
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.lock

# D. 安裝本地專案根目錄
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
```

### 2. 執行 59 項安全與回歸測試
```powershell
.\.venv\Scripts\python.exe -m pytest
```

### 3. 啟動 API 服務
```powershell
.\.venv\Scripts\python.exe -m uvicorn phoenix_auditable_ai_flow.api.app:app --host 127.0.0.1 --port 8101 --reload
```
啟動後使用瀏覽器開啟 Swagger UI 文件頁面：👉 **[http://127.0.0.1:8101/docs](http://127.0.0.1:8101/docs)**

---

## 4-Step HITL 模擬操作

進入 Swagger UI 後，請依序執行以下 4 個步驟：

### 步驟 1：送出正常問題（自動核准）
1. 展開 `POST /v1/questions`，輸入以下 JSON：
   ```json
   {
     "question": "Can I work remotely?",
     "correlation_id": "onboarding-normal-001"
   }
   ```
2. 點擊 **Execute**，確認 Response Body 包含 `workflow_status: "OUTPUT_APPROVED"` 且 `citations` 包含對應的規章參考資訊（如 `DOC-001:CLAUSE-A`）。

### 步驟 2：送出衝突問題（觸發手動覆核掛起）
1. 輸入以下引發標準與緊急規則衝突的問句 JSON：
   ```json
   {
     "question": "What is the travel reimbursement limit under emergency CFO authorization?",
     "correlation_id": "onboarding-conflict-002"
   }
   ```
2. 點擊 **Execute**，此時回應的 `answer_type` 將為 `REVIEW_REQUIRED`。
3. **記下回應中的**：`request_id` (查詢審計) 及 `review_id` (執行核准)。

### 步驟 3：人工作業員核准 (Approve Review)
1. 展開 `POST /v1/reviews/{review_id}/approve`，將上一步取得的 `review_id` 填入路徑參數中。
2. 點擊 **Execute**，確認 Response Body 的 `workflow_status` 變更為 `REVIEW_APPROVED`。

### 步驟 4：查詢審計日誌 (Audit Trail)
1. 展開 `GET /v1/audit/{request_id}`，將 `request_id` 填入路徑參數。
2. 點擊 **Execute**，確認審計日誌完整追溯記錄了該問答生命週期的所有狀態變更（從 `REQUEST_RECEIVED` 到 `REVIEW_RESOLVED`）。

---

## 🔧 疑難排解 (Troubleshooting)

### Q1：啟動服務時出現 `Port 8101 is already in use` 錯誤？
- **排除方式**：最安全的做法是指定其他未占用的連接埠（例如 `8092`）啟動，不建議強制關閉未知進程：
  ```bash
  .\.venv\Scripts\python.exe -m uvicorn phoenix_auditable_ai_flow.api.app:app --host 127.0.0.1 --port 8092
  ```

### Q2：在 PowerShell 另開新分頁後，Clock Override 變數無效？
- **原因**：Powershell 使用 `$env:` 設定的環境變數僅在目前分頁有效。
- **排除方式**：請務必在設定環境變數的同一個 PowerShell 分頁中執行啟動指令：
  ```powershell
  $env:CLOCK_OVERRIDE="2026-01-01"; .\.venv\Scripts\python.exe -m uvicorn phoenix_auditable_ai_flow.api.app:app --host 127.0.0.1 --port 8101
  ```

---

## 從參考架構走向企業落地

如果您已經跑完 Demo，下一步不是購買一個 SaaS 帳號，而是選定一個真實、可衡量的企業流程問題，由 Phoenix 顧問協助完成問題定義、證據盤點、風險排序與導入路線圖。

**建議起點：4 週企業診斷 Pilot**

- 聚焦一個特定診斷主題。
- 先使用去識別資料，不要求開放生產環境。
- 交付問題地圖、風險排序與流程改善路線圖。
- 是否進一步整合，由企業驗收 Pilot 成果後另行決定。

[預約 Phoenix AI 企業診斷與 Demo](https://phoenix-ai-edu.github.io/enterprise-ai-talent-framework/contact.html?utm_source=github&utm_medium=readme&utm_campaign=phoenix_auditable_ai_flow&utm_content=readme_bottom)

開源問題請使用 GitHub Issues；企業導入、培訓及顧問服務請使用上方正式聯絡表單。

---

## 專案治理與參與

- [Project Governance](GOVERNANCE.md)：角色、決策權、Issue/PR、版本、安全、商業與交接規則。
- [Maintainers](MAINTAINERS.md)：公開角色與備援責任表。
- [Maintainer Runbook](docs/MAINTAINER_RUNBOOK.md)：每日、每週、每月、發布及事件處理程序。
- [Contributing](CONTRIBUTING.md)：貢獻流程與 Cleanroom 要求。
- [Security](SECURITY.md)：私密漏洞回報方式。
- [Support](SUPPORT.md)：社群支援與企業服務邊界。
