# BMAD API 端點

## GET /status

檢查 API 服務是否正在執行。

### 請求

- **方法**: `GET`
- **路徑**: `/status`

### 回應

- **狀態碼**: `200 OK`
- **內容類型**: `application/json`
- **主體**:
  ```json
  {
    "service": "BMAD API Service",
    "status": "running",
    "timestamp": "2023-10-27T10:00:00.000Z"
  }
  ```

## POST /codebase/flatten

將程式碼庫目錄扁平化為 XML 檔案。

### 請求

- **方法**: `POST`
- **路徑**: `/codebase/flatten`
- **內容類型**: `application/json`
- **主體**:
  ```json
  {
    "inputDir": "/path/to/input/directory",
    "outputFile": "/path/to/output/file.xml"
  }
  ```

### 回應

#### 成功

- **狀態碼**: `200 OK`
- **內容類型**: `application/json`
- **主體**:
  ```json
  {
    "message": "Codebase flattened successfully",
    "inputDir": "/path/to/input/directory",
    "outputFile": "/path/to/output/file.xml",
    "details": {
      "stdout": "...",
      "stderr": "..."
    }
  }
  ```

#### 錯誤

- **狀態碼**: `400 Bad Request` (缺少 `inputDir` 或 `outputFile`)
- **狀態碼**: `500 Internal Server Error` (扁平化失敗)
- **內容類型**: `application/json`
- **主體**:
  ```json
  {
    "error": "Failed to flatten codebase",
    "details": "Error message"
  }
  ```

## POST /agents/dispatch

調度 BMAD Agent 執行任務。

### 請求

- **方法**: `POST`
- **路徑**: `/agents/dispatch`
- **內容類型**: `application/json`
- **主體**:
  ```json
  {
    "agentName": "AgentName",
    "task": "Description of the task",
    "useLLM": true // 可選，默認為 false
  }
  ```

### 回應

#### 成功 (標準)

- **狀態碼**: `200 OK`
- **內容類型**: `application/json`
- **主體**:
  ```json
  {
    "agent": "AgentName",
    "task": "Description of the task",
    "status": "dispatched",
    "timestamp": "2023-10-27T10:00:00.000Z"
  }
  ```

#### 成功 (使用 LLM)

- **狀態碼**: `200 OK`
- **內容類型**: `application/json`
- **主體**:
  ```json
  {
    "agent": "AgentName",
    "task": "Description of the task",
    "status": "completed_with_llm",
    "result": "Result from the LLM",
    "timestamp": "2023-10-27T10:00:00.000Z"
  }
  ```

#### 錯誤

- **狀態碼**: `400 Bad Request` (缺少 `agentName` 或 `task`)
- **狀態碼**: `500 Internal Server Error` (調度失敗或 LLM 執行失敗)
- **內容類型**: `application/json`
- **主體**:
  ```json
  {
    "error": "Failed to dispatch agent",
    "details": "Error message"
  }
  ```
  或
  ```json
  {
    "error": "Failed to execute task with LLM",
    "details": "Error message"
  }
  ```
