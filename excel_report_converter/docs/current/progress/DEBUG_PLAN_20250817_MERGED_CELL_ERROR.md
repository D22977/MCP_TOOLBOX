# 除錯計畫：修正合併儲存格寫入錯誤

**文件版本**: 1.0
**日期**: 2025-08-17
**狀態**: 計畫中

## 1. 問題描述

在執行 `complete_validation_system.py` 時，所有日期的轉換流程均失敗，並拋出類似 `'MergedCell' object attribute 'value' is read-only` 的錯誤。

## 2. 根本原因分析 (Root Cause Analysis)

經過對 `db_definitions.txt` 的分析，我們確認了問題的根源在於「資料庫規則」與「Excel 範本檔案結構」之間的矛盾。

1.  **規則**：資料庫中的 `variable_cells` 表格，指示程式對 `A1`, `A2`, `B4`, `G3` 等 `basic` 類型的儲存格進行直接的寫入操作。
2.  **現實**：在 `output/generated/監造最佳單一範本.xlsx` 這個範本檔案中，上述儲存格中至少有一個是合併儲存格，但它不是該合併區域的左上角儲存格。
3.  **衝突**：程式遵循規則，試圖直接寫入一個不被允許寫入的儲存格，因此 Excel 函式庫拋出 `read-only` 錯誤，導致流程中斷。

## 3. 解決方案

我們需要修改 `complete_validation_system.py` 中的 `_process_basic_cell` 函數，使其更加健壯，能主動處理合併儲存格，而不是依賴異常處理。

**修正邏輯**：

1.  在寫入任何儲存格前，先檢查該儲存格是否屬於一個合併區域。
2.  如果是，則自動找到該合併區域的左上角儲存格作為真正的寫入目標。
3.  如果不是，則照常直接寫入。

這個修正將從根本上解決此問題，確保程式能正確地將資料填入範本，無論儲存格是否被合併。

## 4. 下一步行動

執行 `replace` 命令，將修正後的 `_process_basic_cell` 函數程式碼更新到 `complete_validation_system.py` 檔案中。
