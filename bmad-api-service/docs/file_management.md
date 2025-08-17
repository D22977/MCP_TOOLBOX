# BMAD API 服務檔案管理

## 概述

本文件描述了 BMAD API 服務的檔案管理策略，特別是與 MCP 工具箱的整合，以確保檔案與資料庫的關聯性，方便管理。

## 檔案結構

```
bmad-api-service/
├── server.js              # 主應用程式進入點
├── package.json           # 專案相依性與腳本
├── README.md              # 專案說明文件
├── .env                   # 環境變數設定檔
├── bmad-project/          # (自動產生) 用於示範的基本 BMAD 專案結構
│   ├── bmad.config.js     # 基本 BMAD 設定
│   └── .bmad-core/        # (自動產生) 核心 BMAD 檔案與 Agent 佔位符
├── mcp-scripts/           # 與 MCP 工具箱互動的 Python 腳本
│   └── llm_query_executor.py # LLM 查詢執行器
├── docs/                  # 專案文件 (使用 MCP 工具管理)
│   ├── README.md          # 文件目錄說明
│   ├── architecture.md    # 架構文件
│   ├── api_endpoints.md   # API 端點文件
│   ├── integration_with_mcp_toolbox.md # MCP 整合文件
│   └── development_guidelines.md # 開發指南
└── tests/                 # 測試檔案
```

## 與 MCP 工具箱的整合

為了實現檔案與資料庫的關聯性，並方便管理，我們將使用 MCP 工具箱提供的檔案系統和記憶體管理工具。

### 1. 使用 MCP 檔案系統工具

所有與 `bmad-api-service` 專案相關的檔案操作，包括創建、讀取、寫入和刪除文件，都應通過 MCP 工具箱的 `filesystem` 工具進行。

```javascript
// server.js 中的範例
const { spawn } = require('child_process');
const path = require('path');

// Helper function to run an MCP Toolbox Python script
const runMcpScript = (scriptName, args = [], envVars = {}) => {
  return new Promise((resolve, reject) => {
    // 定義 Python 腳本的路徑
    const scriptPath = path.join(__dirname, 'mcp-scripts', scriptName);

    // 設置子程序的環境變數
    // 關鍵：我們傳遞 GOOGLE_API_KEY
    const env = { ...process.env, ...envVars };
    
    // 確保 MCP_Toolbox 在 Python 路徑中
    // 根據您的設置調整路徑
    const mcpToolboxPath = path.resolve(__dirname, '..', 'MCP_Toolbox'); 
    env.PYTHONPATH = `${mcpToolboxPath}${path.delimiter}${env.PYTHONPATH || ''}`;

    console.log(`Running MCP script: python ${scriptPath} ${args.join(' ')}`);
    console.log(`PYTHONPATH: ${env.PYTHONPATH}`);
    
    // 生成 Python 程序
    const pythonProcess = spawn('python', [scriptPath, ...args], {
      env: env,
      stdio: ['pipe', 'pipe', 'pipe'] // stdin, stdout, stderr
    });

    let stdout = '';
    let stderr = '';

    pythonProcess.stdout.on('data', (data) => {
      stdout += data.toString();
    });

    pythonProcess.stderr.on('data', (data) => {
      stderr += data.toString();
    });

    pythonProcess.on('close', (code) => {
      if (code === 0) {
        resolve({ stdout, stderr });
      } else {
        reject(new Error(`MCP Script failed with exit code ${code}: ${stderr}`));
      }
    });

    pythonProcess.on('error', (error) => {
      reject(error);
    });
  });
};

// 創建文件的範例
app.post('/create-document', async (req, res) => {
  const { fileName, content } = req.body;

  try {
    // 調用 MCP 工具箱的 Python 腳本來創建文件
    const mcpArgs = ['create-file', fileName, content];
    const result = await runMcpScript('file_manager.py', mcpArgs);
    
    res.json({ message: '文件創建成功', result: result.stdout });
  } catch (error) {
    console.error('創建文件失敗:', error);
    res.status(500).json({ error: '創建文件失敗', details: error.message });
  }
});
```

### 2. 使用 MCP 記憶系統追蹤檔案

所有創建或修改的文件都應在 MCP 工具箱的記憶系統中進行追蹤。這包括文件的路徑、創建時間、修改時間、大小和任何其他相關的元數據。

```python
# mcp-scripts/file_manager.py
"""
使用 MCP 工具箱管理 BMAD API 服務的文件。
"""

import sys
import os
import json
from datetime import datetime

# 確保 MCP_Toolbox 在 Python 路徑中
mcp_toolbox_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'MCP_Toolbox'))
if mcp_toolbox_path not in sys.path:
    sys.path.insert(0, mcp_toolbox_path)

try:
    from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
except ImportError as e:
    print(f"Error importing MCPToolboxManager: {e}", file=sys.stderr)
    sys.exit(1)


def create_file(file_name: str, content: str, project: str = "bmad-api-service") -> dict:
    """
    使用 MCP 工具箱創建文件並記錄到記憶系統。
    
    Args:
        file_name: 要創建的文件名。
        content: 文件內容。
        project: 專案名稱。
        
    Returns:
        操作結果。
    """
    try:
        # 初始化 MCP 工具箱
        toolbox = MCPToolboxManager()
        filesystem = toolbox.load_tool_instance('filesystem')
        memory_system = toolbox.load_tool_instance('memory_system')
        
        # 定義文件路徑
        file_path = os.path.join(os.getcwd(), 'docs', file_name)
        
        # 使用 MCP 檔案系統工具創建文件
        filesystem.write_file(file_path, content)
        
        # 記錄到 MCP 記憶系統
        file_metadata = {
            "file_name": file_name,
            "file_path": file_path,
            "project": project,
            "created_at": datetime.now().isoformat(),
            "size": len(content),
            "type": "documentation"
        }
        
        memory_system.add_memory(
            content=json.dumps(file_metadata, ensure_ascii=False),
            user_id="bmad-api-service",
            metadata={
                "type": "file_creation",
                "project": project,
                "file_name": file_name
            }
        )
        
        return {
            "success": True,
            "message": f"文件 {file_name} 創建成功",
            "file_path": file_path
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"創建文件失敗: {str(e)}"
        }


def main():
    """主執行函數。"""
    if len(sys.argv) < 2:
        print("錯誤: 請提供操作指令。", file=sys.stderr)
        print("用法: python file_manager.py <command> [args...]", file=sys.stderr)
        sys.exit(1)
        
    command = sys.argv[1]
    
    if command == "create-file":
        if len(sys.argv) < 4:
            print("錯誤: create-file 需要文件名和內容。", file=sys.stderr)
            print("用法: python file_manager.py create-file <file_name> <content>", file=sys.stderr)
            sys.exit(1)
            
        file_name = sys.argv[2]
        content = sys.argv[3]
        result = create_file(file_name, content)
        print(json.dumps(result, ensure_ascii=False))
        
    else:
        print(f"錯誤: 未知指令 '{command}'。", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
```

### 3. 自動化文件生成與更新

我們可以創建腳本來自動從程式碼生成文件（例如 API 端點文檔），並將其保存到 `docs` 目錄中，同時更新 MCP 記憶系統。

```python
# mcp-scripts/generate_docs.py
"""
自動從程式碼生成 BMAD API 服務文件。
"""

import sys
import os
import ast
import json
from datetime import datetime

# 確保 MCP_Toolbox 在 Python 路徑中
mcp_toolbox_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'MCP_Toolbox'))
if mcp_toolbox_path not in sys.path:
    sys.path.insert(0, mcp_toolbox_path)

try:
    from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
except ImportError as e:
    print(f"Error importing MCPToolboxManager: {e}", file=sys.stderr)
    sys.exit(1)


def parse_api_endpoints(file_path: str) -> list:
    """
    解析 server.js 文件以提取 API 端點。
    
    Args:
        file_path: server.js 文件的路徑。
        
    Returns:
        API 端點列表。
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    tree = ast.parse(content)
    endpoints = []
    
    # 尋找 app.get 和 app.post 調用
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr in ['get', 'post'] and isinstance(node.func.value, ast.Name) and node.func.value.id == 'app':
                # 提取路徑和回調函數名稱
                if len(node.args) >= 1 and isinstance(node.args[0], ast.Constant):
                    path = node.args[0].value
                    method = node.func.attr.upper()
                    endpoints.append({"method": method, "path": path})
                    
    return endpoints


def generate_api_docs(endpoints: list) -> str:
    """
    生成 API 文件內容。
    
    Args:
        endpoints: API 端點列表。
        
    Returns:
        API 文件內容。
    """
    doc_content = "# BMAD API 端點 (自動生成)\n\n"
    doc_content += "## 端點列表\n\n"
    
    for endpoint in endpoints:
        doc_content += f"- `{endpoint['method']} {endpoint['path']}`\n"
        
    doc_content += "\n## 詳細說明\n\n"
    doc_content += "請參閱 `docs/api_endpoints.md` 以獲取詳細的請求和回應格式。\n"
    
    return doc_content


def main():
    """主執行函數。"""
    try:
        # 初始化 MCP 工具箱
        toolbox = MCPToolboxManager()
        filesystem = toolbox.load_tool_instance('filesystem')
        memory_system = toolbox.load_tool_instance('memory_system')
        
        # 解析 API 端點
        server_js_path = os.path.join(os.getcwd(), 'server.js')
        endpoints = parse_api_endpoints(server_js_path)
        
        # 生成文件內容
        doc_content = generate_api_docs(endpoints)
        
        # 保存文件
        doc_file_path = os.path.join(os.getcwd(), 'docs', 'api_endpoints_auto.md')
        filesystem.write_file(doc_file_path, doc_content)
        
        # 記錄到 MCP 記憶系統
        file_metadata = {
            "file_name": "api_endpoints_auto.md",
            "file_path": doc_file_path,
            "project": "bmad-api-service",
            "created_at": datetime.now().isoformat(),
            "size": len(doc_content),
            "type": "auto-generated-documentation",
            "source": "server.js"
        }
        
        memory_system.add_memory(
            content=json.dumps(file_metadata, ensure_ascii=False),
            user_id="bmad-api-service",
            metadata={
                "type": "auto_doc_generation",
                "project": "bmad-api-service",
                "file_name": "api_endpoints_auto.md"
            }
        )
        
        print(json.dumps({
            "success": True,
            "message": "API 文件生成成功",
            "file_path": doc_file_path
        }, ensure_ascii=False))
        
    except Exception as e:
        print(json.dumps({
            "success": False,
            "error": f"生成 API 文件失敗: {str(e)}"
        }, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
```

## 文件格式與轉換

為了實現無縫的文件格式轉換，我們可以利用 MCP 工具箱或其他可用的工具（如 Pandoc）。

### 使用 Pandoc 進行格式轉換

雖然 Pandoc 是一個外部工具，但我們可以通過 MCP 工具箱的 `http` 或 `shell` 工具來調用它。

```python
# mcp-scripts/convert_doc.py
"""
使用 Pandoc 將文件轉換為不同格式。
"""

import sys
import os
import subprocess
import json
from datetime import datetime

# 確保 MCP_Toolbox 在 Python 路徑中
mcp_toolbox_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'MCP_Toolbox'))
if mcp_toolbox_path not in sys.path:
    sys.path.insert(0, mcp_toolbox_path)

try:
    from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
except ImportError as e:
    print(f"Error importing MCPToolboxManager: {e}", file=sys.stderr)
    sys.exit(1)


def convert_document(input_file: str, output_format: str) -> dict:
    """
    使用 Pandoc 將文件轉換為指定格式。
    
    Args:
        input_file: 輸入文件路徑。
        output_format: 輸出格式 (pdf, docx, html 等)。
        
    Returns:
        轉換結果。
    """
    try:
        # 初始化 MCP 工具箱
        toolbox = MCPToolboxManager()
        filesystem = toolbox.load_tool_instance('filesystem')
        
        # 檢查輸入文件是否存在
        if not os.path.exists(input_file):
            return {
                "success": False,
                "error": f"輸入文件 {input_file} 不存在。"
            }
            
        # 構建輸出文件路徑
        base_name = os.path.splitext(input_file)[0]
        output_file = f"{base_name}.{output_format}"
        
        # 構建 Pandoc 命令
        command = [
            "pandoc",
            input_file,
            "-o", output_file
        ]
        
        # 執行 Pandoc 命令
        result = subprocess.run(command, capture_output=True, text=True)
        
        if result.returncode == 0:
            return {
                "success": True,
                "message": f"文件 {input_file} 已成功轉換為 {output_format} 格式。",
                "output_file": output_file
            }
        else:
            return {
                "success": False,
                "error": f"Pandoc 轉換失敗: {result.stderr}"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": f"文件轉換失敗: {str(e)}"
        }


def main():
    """主執行函數。"""
    if len(sys.argv) < 3:
        print("錯誤: 請提供輸入文件和輸出格式。", file=sys.stderr)
        print("用法: python convert_doc.py <input_file> <output_format>", file=sys.stderr)
        sys.exit(1)
        
    input_file = sys.argv[1]
    output_format = sys.argv[2]
    
    result = convert_document(input_file, output_format)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
```

## 最佳實踐

### 1. 一致性

確保所有文件都遵循一致的結構和格式。

### 2. 版本控制

所有文件都應包含版本資訊和最後更新日期。

### 3. 自動化

盡可能自動化文件的創建、更新和轉換過程。

### 4. 可追溯性

通過 MCP 記憶系統，確保所有文件變更都是可追溯的。

### 5. 安全性

避免在文件中存儲敏感資訊，如 API 金鑰或密碼。