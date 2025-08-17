# BMAD API Service C4 模型

此目錄包含 BMAD API Service 的 C4 模型圖表。

## C4 模型層次

C4 模型提供了一種分層的方式來描述軟體架構：

1.  **Context (上下文)**: 系統與其用戶和其他系統的關係。
2.  **Containers (容器)**: 系統內部的應用程序和數據存儲。
3.  **Components (組件)**: 容器內部的模組或類別。
4.  **Code (程式碼)**: 組件的實際程式碼實現（通常由 IDE 或其他工具處理）。

## 圖表列表

- [系統上下文圖 (C1)](system_context.md)
- [容器圖 (C2)](containers.md)
- [組件圖 (C3)](components.md)

## 工具

這些圖表是使用 Mermaid 語法創建的，可以使用各種工具進行渲染，例如：

- [Mermaid Live Editor](https://mermaid.live/)
- VS Code 的 Mermaid 擴充功能
- 將 Markdown 文件轉換為 HTML 的工具（如 Pandoc），並包含 Mermaid 支持