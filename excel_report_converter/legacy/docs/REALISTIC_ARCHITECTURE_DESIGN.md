# 🏗️ 現實版架構設計 - Template-Based Converter

## 📅 **更新日期**: 2025-08-05 19:15

## ⚠️ **現實檢查結果**

基於實際工具可用性檢查，修正架構設計：

### **實際可用工具**
- ✅ **Pandas**: Excel讀取和資料分析
- ✅ **OpenPyXL**: 完整Excel讀寫和格式化
- ❌ **Context7 MCP**: 只是包裝器，外部服務不可用
- ❌ **MCP工具箱**: 註冊的7個工具都不存在

## 🏛️ **修正後的三層架構**

### **架構圖**

```mermaid
graph TB
    subgraph "內容分析層 (Content Analysis Layer)"
        A[FixedContentAnalyzer<br/>基於規則分析]
        B[TemplateStructureAnalyzer<br/>結構分析]
        C[OptimizationCalculator<br/>效率計算]
    end
    
    subgraph "範本生成層 (Template Generation Layer)"
        D[BlankTemplateGenerator<br/>OpenPyXL生成]
        E[PlaceholderManager<br/>占位符管理]
        F[StyleManager<br/>OpenPyXL格式化]
    end
    
    subgraph "轉換執行層 (Conversion Execution Layer)"
        G[DataExtractor<br/>Pandas讀取]
        H[RuleBasedConverter<br/>規則轉換]
        I[TemplateFiller<br/>OpenPyXL填充]
        J[QualityValidator<br/>規則驗證]
    end
    
    K[營造日報Excel] --> G
    G --> H
    H --> I
    D --> I
    I --> L[監造日報Excel]
    J --> L
    
    M[轉換規則庫] --> H
    N[驗證規則庫] --> J
```

## 🔧 **核心組件重新設計**

### **1. 內容分析層 (基於規則)**
```python
class FixedContentAnalyzer:
    """基於規則的內容分析器"""
    
    def __init__(self):
        self.analysis_rules = self._load_analysis_rules()
    
    def analyze_content_structure(self, excel_file: str) -> ContentAnalysis:
        """使用Pandas分析Excel結構"""
        df = pd.read_excel(excel_file, sheet_name=None)  # 讀取所有工作表
        return self._apply_analysis_rules(df)
    
    def _load_analysis_rules(self) -> dict:
        """載入預定義的分析規則"""
        return {
            'fixed_patterns': ['工程名稱:', '監造單位:', '填報日期:'],
            'dynamic_patterns': ['[A-Z0-9-]+', r'\\d{4}/\\d{2}/\\d{2}'],
            'structure_signatures': {
                'supervision': {'rows': 34, 'cols': 10},
                'construction': {'rows': 55, 'cols': 10}
            }
        }
```

### **2. 範本生成層 (OpenPyXL)**
```python
class BlankTemplateGenerator:
    """使用OpenPyXL生成空白範本"""
    
    def generate_supervision_template(self) -> str:
        """生成監造日報空白範本"""
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, Border, Side
        
        wb = Workbook()
        ws = wb.active
        ws.title = "監造日報範本"
        
        # 設定固定結構
        self._setup_fixed_structure(ws)
        self._setup_placeholders(ws)
        self._apply_formatting(ws)
        
        template_path = 'templates/supervision_daily_blank_template.xlsx'
        wb.save(template_path)
        return template_path
    
    def _setup_fixed_structure(self, ws):
        """設定固定結構"""
        # 標題
        ws['A1'] = '公共工程監造報表'
        ws.merge_cells('A1:J1')
        
        # 基本資訊標籤
        ws['A3'] = '工程名稱:'
        ws['F3'] = '填報日期:'
        ws['A4'] = '監造單位:'
        ws['F4'] = '工程地點:'
```

### **3. 轉換執行層 (Pandas + OpenPyXL)**
```python
class DataExtractor:
    """使用Pandas提取資料"""
    
    def extract_construction_data(self, excel_file: str) -> dict:
        """從營造日報提取資料"""
        # 讀取所有工作表
        sheets = pd.read_excel(excel_file, sheet_name=None)
        
        extracted_data = {}
        for sheet_name, df in sheets.items():
            extracted_data[sheet_name] = self._extract_sheet_data(df)
        
        return extracted_data
    
    def _extract_sheet_data(self, df: pd.DataFrame) -> dict:
        """提取單個工作表資料"""
        data = {}
        
        # 使用規則提取關鍵資料
        for idx, row in df.iterrows():
            for col_idx, cell_value in enumerate(row):
                if pd.notna(cell_value):
                    cell_str = str(cell_value)
                    
                    # 工程名稱
                    if '工程名稱' in cell_str and ':' in cell_str:
                        data['project_name'] = cell_str.split(':')[1].strip()
                    
                    # 日期
                    if '日期' in cell_str and ':' in cell_str:
                        data['report_date'] = cell_str.split(':')[1].strip()
        
        return data

class RuleBasedConverter:
    """基於規則的智能轉換器"""
    
    def __init__(self):
        self.conversion_rules = self._load_conversion_rules()
    
    def convert_data(self, construction_data: dict) -> dict:
        """轉換營造資料為監造格式"""
        supervision_data = {}
        
        for key, value in construction_data.items():
            # 應用轉換規則
            if key in self.conversion_rules:
                rule = self.conversion_rules[key]
                supervision_data[rule['target']] = self._apply_rule(value, rule)
            else:
                supervision_data[key] = value
        
        return supervision_data
    
    def _load_conversion_rules(self) -> dict:
        """載入轉換規則"""
        return {
            'contractor_name': {
                'target': 'supervision_unit',
                'transformation': 'replace_suffix',
                'params': {'old': '承攬廠商', 'new': '監造單位'}
            },
            'construction_content': {
                'target': 'supervision_content',
                'transformation': 'content_mapping',
                'params': {'mapping': self._get_content_mapping()}
            }
        }

class TemplateFiller:
    """使用OpenPyXL填充範本"""
    
    def fill_template(self, template_path: str, data: dict) -> str:
        """填充範本"""
        from openpyxl import load_workbook
        
        wb = load_workbook(template_path)
        ws = wb.active
        
        # 替換占位符
        for row in ws.iter_rows():
            for cell in row:
                if cell.value and isinstance(cell.value, str):
                    for placeholder, value in data.items():
                        placeholder_pattern = f'[{placeholder.upper()}]'
                        if placeholder_pattern in cell.value:
                            cell.value = cell.value.replace(placeholder_pattern, str(value))
        
        # 儲存結果
        output_path = f'output/supervision_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        wb.save(output_path)
        return output_path
```

## 📊 **效能目標調整**

### **現實版效能指標**
- **轉換時間**: <3秒 (不依賴外部MCP服務)
- **準確率**: 90%以上 (基於規則驗證)
- **維護性**: 高 (純Python庫，無外部依賴)

### **實作優先級**
1. **高優先級**: Pandas + OpenPyXL 基礎功能
2. **中優先級**: 規則引擎和驗證機制
3. **低優先級**: MCP增強功能 (可選)

## 🔄 **修正後的資料流程**

### **簡化轉換流程**
1. **輸入**: 營造日報Excel檔案
2. **讀取**: Pandas讀取和解析
3. **分析**: 規則引擎分析結構
4. **轉換**: 規則引擎轉換資料
5. **載入**: OpenPyXL載入空白範本
6. **填充**: 占位符替換
7. **驗證**: 規則驗證品質
8. **輸出**: 監造日報Excel檔案

## 💡 **關鍵修正決策**

### **決策1: 放棄MCP依賴**
- **原因**: Context7服務不可用，工具箱工具不存在
- **替代**: 基於規則的智能轉換
- **優勢**: 無外部依賴，更可靠

### **決策2: 純Python庫架構**
- **核心**: Pandas + OpenPyXL
- **優勢**: 成熟穩定，功能完整
- **風險**: 較少智能化，需要更多規則

### **決策3: 規則引擎設計**
- **轉換規則**: 預定義的營造→監造對應規則
- **驗證規則**: 資料完整性和格式檢查
- **擴展性**: 可以後續添加更多規則

## 🚀 **實作建議**

### **立即行動**
1. **確認Python庫**: 確保pandas和openpyxl已安裝
2. **建立規則庫**: 定義轉換和驗證規則
3. **實作核心功能**: 先實作基本轉換流程
4. **測試驗證**: 使用實際資料測試

### **成功標準**
- 轉換時間<3秒
- 準確率>90%
- 無外部服務依賴
- 完整錯誤處理

---

**架構修正人**: Kiro AI Assistant  
**修正時間**: 2025-08-05 19:15  
**基於**: MCP工具實際可用性檢查結果