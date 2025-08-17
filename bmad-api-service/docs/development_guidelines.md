# BMAD API 服務開發指南

## 概述

此文件概述了 BMAD API 服務的開發原則和指南，以確保程式碼品質、一致性和可維護性。

## 開發原則

### 1. 撰寫詳細註解

所有程式碼都應包含清晰、詳細的註解，解釋其目的、邏輯和潛在的陷阱，便於後續維護和他人理解。

### 2. 使用繁體中文

所有程式碼內的註解、變數名稱（若語意相關）及文件皆使用繁體中文，以保持專案的一致性。

### 3. 使用 MCP 工具協助開發

積極整合和利用 MCP Toolbox 提供的工具和功能，特別是其記憶體管理和 LLM 整合能力，以提升開發效率和系統智慧。

### 4. 多與開發者交流

在開發過程中，主動與其他開發者溝通協作，分享進度、討論問題，並積極尋求回饋，以確保專案符合需求且易於維護。

### 5. 使用 Python 開發遵守 FP8 規範

所有未來新增或整合的 Python 程式碼（例如，用於與 MCP Toolbox 互動的腳本）將遵循 FP8 (Future Python 8) 規範，確保程式碼的現代性、可讀性和可維護性。

## FP8 規範詳細說明

FP8 規範是一套用於現代 Python 開發的最佳實踐，旨在提高程式碼品質和可維護性。

### 1. 型別提示 (Type Hints)

所有函數和方法都應使用型別提示來明確參數和返回值的型別。

```python
# 好的範例
def add_numbers(a: int, b: int) -> int:
    """將兩個整數相加。"""
    return a + b

# 需要改進的範例
def add_numbers(a, b):
    return a + b
```

### 2. 文件字串 (Docstrings)

所有模組、類別、函數和方法都應包含描述其功能、參數、返回值和例外的文件字串。

```python
# 好的範例
def calculate_area(length: float, width: float) -> float:
    """
    計算矩形的面積。
    
    Args:
        length: 矩形的長度。
        width: 矩形的寬度。
        
    Returns:
        矩形的面積。
        
    Raises:
        ValueError: 如果長度或寬度為負數。
    """
    if length < 0 or width < 0:
        raise ValueError("長度和寬度必須為非負數。")
    return length * width
```

### 3. 現代 Python 語法

使用現代 Python 語法和特性，如 f-字串、路徑庫 (pathlib)、資料類別 (dataclasses) 等。

```python
# 好的範例
from pathlib import Path

file_path = Path("data") / "input.txt"
print(f"讀取檔案: {file_path}")

# 需要改進的範例
import os

file_path = os.path.join("data", "input.txt")
print("讀取檔案: " + file_path)
```

### 4. 錯誤處理

使用適當的例外處理來管理錯誤，避免使用過於寬泛的例外捕獲。

```python
# 好的範例
try:
    with open("file.txt", "r") as f:
        data = f.read()
except FileNotFoundError:
    print("找不到檔案。")
except IOError:
    print("讀取檔案時發生錯誤。")

# 需要改進的範例
try:
    with open("file.txt", "r") as f:
        data = f.read()
except Exception:
    print("發生錯誤。")
```

### 5. 測試

為所有關鍵功能編寫單元測試，確保程式碼的正確性和可靠性。

```python
# 好的範例
import unittest

def add_numbers(a, b):
    return a + b

class TestAddNumbers(unittest.TestCase):
    def test_add_positive_numbers(self):
        self.assertEqual(add_numbers(1, 2), 3)
        
    def test_add_negative_numbers(self):
        self.assertEqual(add_numbers(-1, -2), -3)
```

### 6. 程式碼風格

遵循 PEP 8 程式碼風格指南，並使用工具（如 black, flake8）進行自動格式化和檢查。

## 專案結構指南

### Node.js 程式碼

- 使用清晰的模組化結構。
- 將相關功能分組到單獨的檔案或目錄中。
- 遵循 Express.js 最佳實踐。

### Python 程式碼 (與 MCP 整合)

- 遵循 FP8 規範。
- 使用 `mcp-scripts` 目錄存放與 MCP 整合的腳本。
- 確保 Python 腳本可以直接從命令行執行，並能通過環境變數接收參數。

## 程式碼審查

所有程式碼在合併到主分支之前都應經過程式碼審查。審查應關注：

- 程式碼品質和可讀性。
- 是否符合開發原則和 FP8 規範。
- 是否正確使用了 MCP 工具。
- 是否有適當的錯誤處理和測試。
