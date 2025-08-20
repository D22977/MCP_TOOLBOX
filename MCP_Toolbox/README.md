# MCP 工具箱實現

這個項目展示了一個完整的 MCP (Model Context Protocol) 工具箱實現，包含多種工具和系統組件。

## 結構

- `core/` - 核心模組
- `tools/` - 個別工具實現
- `systems/` - 系統級整合
- `examples/` - 使用示例

## 核心功能

1. **工具管理**: 統一的工具註冊和調用機制
2. **Excel 處理**: 高級 Excel 文件處理功能
3. **資料庫管理**: SQLite 資料庫操作
4. **記憶系統**: 智能記憶管理
5. **模板引擎**: 靈活的文檔生成系統
6. **LLM 集成**: Ollama LLM 服務集成

## 安裝

```bash
pip install -r requirements.txt
```

## 使用

詳細使用方法請參見 `examples/` 目錄中的示例。

## Ollama MCP 子模組

本工具箱包含一個 Ollama MCP 子模組，提供與 Ollama LLM 服務的集成：

- 文本生成
- 對話交互
- 嵌入向量生成
- 模型管理

### 設置說明

1. 安裝 Ollama: 訪問 https://ollama.com 下載並安裝
2. 拉取模型: `ollama pull llama3` (或其他所需模型)
3. 運行演示: `python examples/ollama_mcp_demo.py`

## 說明

存放各種MCP的TOOLBOX，提供連接層讓各種多智體或者AI系統快速連接使用工具並且存放在本地的資料庫