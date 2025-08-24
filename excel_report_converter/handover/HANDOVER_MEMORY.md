# 🧠 交接記憶 (Handover Memory) - 更新於 2025-08-20

**版本**: 6.0
**狀態**: 循環驗證中 (In Circular Validation)

## 🎯 當前狀態與核心任務

專案當前處於一個迭代式的「循環驗證」階段。我們已經開發了核心的轉換邏輯，但其產出的 Excel 檔案在與「黃金標準 (Golden Standard)」檔案進行100%比對測試時失敗。

### 核心問題
經過除錯 (`DEBUG_PLAN_20250817_MERGED_CELL_ERROR.md`)，問題根源已被定位於 `openpyxl` 函式庫的 `copy.copy()` 功能。在複製工作表時，此功能會**破壞合併儲存格 (Merged Cells) 的設定**，導致後續驗證出現大量格式不匹配的錯誤 (高達51%)，這掩蓋了真正的資料填充問題。

### 當前解決方案
為了解決此問題，我們已放棄了「先複製工作表、再修改內容」的舊方法。目前正在 `complete_validation_system.py` 中實施一套全新的、兩階段的生成方案：

1.  **格式建立器 (`FormatBuilder`)**: 此模組的職責是讀取資料庫中的範本格式定義，建立一個包含所有正確格式（包含合併儲存格、樣式等）但**完全空白**的 Excel 範本。
2.  **資料填充器 (`DataFiller`)**: 此模組接收由 `FormatBuilder` 產生的空白範本，然後從資料庫讀取變動資料，並將其精確填入對應的儲存格中。

### 循環驗證流程
當前的開發循環如下：
1.  **執行**: 運行 `complete_validation_system.py` 以實施並測試新的 `FormatBuilder` / `DataFiller` 邏輯，生成新的報表。
2.  **驗證**: 運行 `tests/test_100_percent_accuracy.py` 將生成的報表與資料庫中的黃金標準檔案進行逐一儲存格比對。
3.  **分析**: 檢查 `output/validation_results/` 中的驗證報告，找出不匹配之處。
4.  **修正**: 回到 `complete_validation_system.py` 中，持續修正生成邏輯。
5.  **重複**此循環，直到驗證準確率達到 100%。

---

## 🔥 下一步行動計畫 (Next Steps)

**首要目標：完成 `complete_validation_system.py` 的重構，使其通過 100% 準確率驗證。**

### 具體任務
1.  **分析最新的驗證報告**: 仔細檢查 `output/validation_results/` 中最新的報告，確定當前最主要的錯誤模式。
2.  **聚焦 `FormatBuilder`**: 確保空白範本的格式（特別是合併儲存格）與黃金標準完全一致。
3.  **調試 `DataFiller`**: 確保資料被填入到正確的儲存格，且沒有引入任何格式變更。
4.  **迭代測試**: 持續執行驗證循環，直到所有儲存格的內容與格式都匹配為止。

---

## 📚 專案歷史與架構演進

本節簡要回顧專案的技術演進，以提供完整的上下文。

1.  **階段一：基本範本填充**
    *   **方法**: 使用單一的靜態監造範本，從營造報表提取資料後進行填充。
    *   **遇到的問題**: 無法處理「快照日」的動態行插入需求，導致結構錯誤。

2.  **階段二：混合模式 (範本 + 動態插入)**
    *   **方法**: 引入「智能範本選擇器」，根據是否為快照日，選擇「普通範本」或「快照範本」。對快照範本，額外使用「動態插入引擎」來處理新增的施工項目行，並向下位移其他內容。
    *   **遇到的問題**: 雖然邏輯上可行，但在實現時，驗證報告顯示大量非預期的格式錯誤。

3.  **階段三：循環驗證與根源定位 (當前階段)**
    *   **發現**: 透過 `DEBUG_PLAN`，發現問題根源是 `openpyxl` 的複製功能破壞了合併儲存格。
    *   **確立新架構**: 確立了當前的 `FormatBuilder` + `DataFiller` 兩階段生成架構，以從根本上避免此問題。專案的重心從「開發新功能」轉向「在精確的驗證循環中完成重構」。

---
**最後更新**: 2025-08-20


## 🚀 2025年8月23日更新：資料庫架構 V3 重構完成

**狀態**: `enhanced_excel_parser.py` 已完成核心重構，準備好建立 V3 資料庫架構並導入資料。

---

### ✅ 已完成的工作

1.  **`enhanced_excel_parser.py` 重構**:
    *   已修改 `setup_database()` 函數，現在它將建立以下三個新的資料表：
        *   `reports`: 儲存每個解析檔案的元數據（檔名、報表類別、週期、是否為快照、報表日期）。
        *   `normal_cell_data`: 儲存所有非快照報表的儲存格詳細資料。
        *   `snapshot_cell_data`: 儲存所有快照報表的儲存格詳細資料，並新增 `is_dynamic_block_member` 欄位，用於標記 A10+(X) 動態區塊的儲存格。
    *   已修改 `save_complete_format_data()` 函數，使其能夠：
        *   識別報表屬性（營造/監造、日/週/月、快照）。
        *   將報表元數據插入 `reports` 表。
        *   根據報表是否為快照，將儲存格資料精確地插入 `normal_cell_data` 或 `snapshot_cell_data`。
        *   在插入 `snapshot_cell_data` 時，會根據儲存格的行號（簡化邏輯：行號 >= 10）設定 `is_dynamic_block_member` 欄位。
    *   已新增 `_identify_report_attributes()` 輔助函數，用於根據檔名和總行數（簡化邏輯）判斷報表屬性。

### ⚠️ 待辦事項 / 下一個 AI 的任務

1.  **執行 `enhanced_excel_parser.py`**:
    *   **目標**: 運行 `excel_report_converter/src/input_layer/enhanced_excel_parser.py` 來解析 `FILE_CONVERT_DIR`（在 `src/config/constants.py` 中定義）下的原始 Excel 檔案，並將資料導入新的 V3 資料庫結構。
    *   **命令範例**: `python -X utf8 excel_report_converter/src/input_layer/enhanced_excel_parser.py`
    *   **注意事項**: 確保 `FILE_CONVERT_DIR` 指向包含原始 Excel 報表的正確目錄。

2.  **更新 `complete_validation_system.py`**:
    *   **目標**: 修改 `excel_report_converter/tools/misc/complete_validation_system.py`，使其從新的 `normal_cell_data` 和 `snapshot_cell_data` 表格中讀取資料，而不是舊的 `complete_cell_data`。
    *   **關鍵修改點**: `_read_source_data()` 函數需要更新其 SQL 查詢和邏輯，以適應新的表格結構和 `is_dynamic_block_member` 欄位。

3.  **更新 `tests/test_100_percent_accuracy.py`**:
    *   **目標**: 修改測試腳本，使其能夠針對新的 V3 資料庫結構進行驗證。
    *   **關鍵修改點**: 確保測試能夠正確地從 `normal_cell_data` 和 `snapshot_cell_data` 中讀取數據進行比對。

4.  **繼續「循環驗證」**:
    *   在上述更新完成後，繼續執行 `complete_validation_system.py` 和 `tests/test_100_percent_accuracy.py`，分析驗證報告，並持續修正程式碼，直到達到 100% 的準確率。
