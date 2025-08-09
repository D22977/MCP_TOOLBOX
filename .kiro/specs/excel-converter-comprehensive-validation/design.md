# Excel 轉換系統完整驗證設計

## 概述

設計一個完整的驗證系統，解決當前驗證中的局限性，確保資料讀取完整性和輸出正確性。

## 系統架構

### 驗證系統組件

```
📁 完整驗證系統
├── 🔍 資料完整性驗證器 (DataIntegrityValidator)
│   ├── 真實檔案解析驗證
│   ├── 欄位完整性檢查
│   └── 資料類型驗證
├── 📊 輸出正確性驗證器 (OutputCorrectnessValidator)
│   ├── 資料對應驗證
│   ├── 格式標準檢查
│   └── 內容完整性驗證
├── 🔄 端到端驗證器 (EndToEndValidator)
│   ├── 完整流程測試
│   ├── 資料一致性追蹤
│   └── 效能監控
├── 🧪 測試資料管理器 (TestDataManager)
│   ├── 真實檔案樣本庫
│   ├── 異常測試案例
│   └── 基準資料集
└── 📋 驗證報告生成器 (ValidationReportGenerator)
    ├── 詳細驗證結果
    ├── 問題診斷報告
    └── 可視化展示
```

## 詳細設計

### 1. 資料完整性驗證器 (DataIntegrityValidator)

#### 真實檔案解析驗證
```python
class DataIntegrityValidator:
    def validate_file_parsing(self, excel_file_path: str) -> ValidationResult:
        """驗證真實檔案解析的完整性"""
        
        # 1. 使用 openpyxl 直接讀取原始檔案作為基準
        baseline_data = self._extract_baseline_data(excel_file_path)
        
        # 2. 使用系統解析器解析同一檔案
        parser = EnhancedExcelParser()
        parsed_data = parser.parse_excel_file_comprehensive(excel_file_path)
        
        # 3. 逐欄位比對驗證
        comparison_result = self._compare_data_completeness(
            baseline_data, 
            parsed_data
        )
        
        return ValidationResult(
            file_path=excel_file_path,
            completeness_score=comparison_result.completeness_score,
            missing_fields=comparison_result.missing_fields,
            incorrect_values=comparison_result.incorrect_values,
            parsing_errors=comparison_result.parsing_errors
        )
    
    def _extract_baseline_data(self, file_path: str) -> BaselineData:
        """使用 openpyxl 提取基準資料"""
        import openpyxl
        
        workbook = openpyxl.load_workbook(file_path)
        baseline = BaselineData()
        
        for sheet_name in workbook.sheetnames:
            worksheet = workbook[sheet_name]
            sheet_data = {}
            
            # 提取所有非空儲存格
            for row in worksheet.iter_rows():
                for cell in row:
                    if cell.value is not None:
                        cell_ref = f"{cell.column_letter}{cell.row}"
                        sheet_data[cell_ref] = {
                            'value': cell.value,
                            'data_type': type(cell.value).__name__,
                            'number_format': cell.number_format,
                            'font': self._extract_font_info(cell.font),
                            'fill': self._extract_fill_info(cell.fill)
                        }
            
            baseline.sheets[sheet_name] = sheet_data
        
        return baseline
    
    def _compare_data_completeness(self, baseline: BaselineData, 
                                 parsed: Dict[str, Any]) -> ComparisonResult:
        """比對資料完整性"""
        result = ComparisonResult()
        
        # 比對工作表數量
        baseline_sheets = set(baseline.sheets.keys())
        parsed_sheets = set(sheet['sheet_name'] for sheet in parsed.get('sheets_analysis', []))
        
        result.missing_sheets = baseline_sheets - parsed_sheets
        result.extra_sheets = parsed_sheets - baseline_sheets
        
        # 逐工作表比對儲存格資料
        for sheet_name in baseline_sheets & parsed_sheets:
            baseline_cells = baseline.sheets[sheet_name]
            parsed_sheet = next(
                (s for s in parsed.get('sheets_analysis', []) 
                 if s['sheet_name'] == sheet_name), 
                None
            )
            
            if parsed_sheet:
                parsed_cells = parsed_sheet.get('cell_data', {})
                
                # 比對每個儲存格
                for cell_ref, baseline_cell in baseline_cells.items():
                    if cell_ref not in parsed_cells:
                        result.missing_fields.append({
                            'sheet': sheet_name,
                            'cell': cell_ref,
                            'expected_value': baseline_cell['value']
                        })
                    else:
                        parsed_cell = parsed_cells[cell_ref]
                        if not self._values_match(baseline_cell['value'], parsed_cell.get('value')):
                            result.incorrect_values.append({
                                'sheet': sheet_name,
                                'cell': cell_ref,
                                'expected': baseline_cell['value'],
                                'actual': parsed_cell.get('value')
                            })
        
        # 計算完整性分數
        total_cells = sum(len(sheet_data) for sheet_data in baseline.sheets.values())
        missing_count = len(result.missing_fields)
        incorrect_count = len(result.incorrect_values)
        
        result.completeness_score = max(0, 100 - ((missing_count + incorrect_count) / total_cells * 100))
        
        return result
```

#### 關鍵欄位識別驗證
```python
def validate_key_field_extraction(self, file_path: str) -> KeyFieldValidationResult:
    """驗證關鍵欄位識別的準確性"""
    
    # 1. 手動標註的關鍵欄位基準資料
    expected_fields = self._load_expected_key_fields(file_path)
    
    # 2. 系統自動識別的關鍵欄位
    parser = EnhancedExcelParser()
    analysis = parser.parse_excel_file_comprehensive(file_path)
    identified_fields = analysis.get('key_data', {})
    
    # 3. 比對驗證
    validation_result = KeyFieldValidationResult()
    
    for field_name, expected_info in expected_fields.items():
        if field_name in identified_fields:
            identified_info = identified_fields[field_name]
            
            # 驗證值是否正確
            if self._values_match(expected_info['value'], identified_info.get('value')):
                validation_result.correct_identifications.append(field_name)
            else:
                validation_result.incorrect_values.append({
                    'field': field_name,
                    'expected': expected_info['value'],
                    'identified': identified_info.get('value')
                })
        else:
            validation_result.missing_identifications.append(field_name)
    
    # 檢查是否有多餘的識別
    for field_name in identified_fields:
        if field_name not in expected_fields:
            validation_result.extra_identifications.append(field_name)
    
    return validation_result
```

### 2. 輸出正確性驗證器 (OutputCorrectnessValidator)

#### 資料對應驗證
```python
class OutputCorrectnessValidator:
    def validate_data_mapping(self, input_file: str, output_file: str) -> MappingValidationResult:
        """驗證輸入資料到輸出資料的正確對應"""
        
        # 1. 解析輸入檔案
        input_parser = EnhancedExcelParser()
        input_analysis = input_parser.parse_excel_file_comprehensive(input_file)
        
        # 2. 解析輸出檔案
        output_data = self._parse_output_file(output_file)
        
        # 3. 建立欄位對應關係
        field_mappings = self._get_field_mappings()
        
        # 4. 驗證每個對應關係
        validation_result = MappingValidationResult()
        
        for input_field, output_field in field_mappings.items():
            input_value = self._extract_field_value(input_analysis, input_field)
            output_value = self._extract_output_value(output_data, output_field)
            
            if input_value is not None and output_value is not None:
                if self._values_equivalent(input_value, output_value, input_field):
                    validation_result.correct_mappings.append({
                        'input_field': input_field,
                        'output_field': output_field,
                        'value': input_value
                    })
                else:
                    validation_result.incorrect_mappings.append({
                        'input_field': input_field,
                        'output_field': output_field,
                        'input_value': input_value,
                        'output_value': output_value
                    })
            elif input_value is not None:
                validation_result.missing_mappings.append({
                    'input_field': input_field,
                    'input_value': input_value,
                    'expected_output_field': output_field
                })
        
        return validation_result
    
    def _parse_output_file(self, output_file: str) -> Dict[str, Any]:
        """解析輸出檔案內容"""
        import openpyxl
        
        workbook = openpyxl.load_workbook(output_file)
        output_data = {}
        
        for sheet_name in workbook.sheetnames:
            worksheet = workbook[sheet_name]
            sheet_data = {}
            
            for row in worksheet.iter_rows():
                for cell in row:
                    if cell.value is not None:
                        cell_ref = f"{cell.column_letter}{cell.row}"
                        sheet_data[cell_ref] = cell.value
            
            output_data[sheet_name] = sheet_data
        
        return output_data
    
    def _get_field_mappings(self) -> Dict[str, str]:
        """獲取欄位對應關係"""
        return {
            'fill_date': '工作日期',
            'project_name': '工程名稱',
            'responsible_person': '監造工程師',
            'actual_cost': '當日支出',
            'progress': '累計進度'
        }
```

#### 格式標準檢查
```python
def validate_output_format(self, output_file: str) -> FormatValidationResult:
    """驗證輸出檔案格式是否符合監造標準"""
    
    # 1. 載入監造標準範本
    standard_template = self._load_standard_template()
    
    # 2. 解析輸出檔案結構
    output_structure = self._analyze_file_structure(output_file)
    
    # 3. 比對格式標準
    validation_result = FormatValidationResult()
    
    # 檢查必要工作表
    required_sheets = standard_template.required_sheets
    for sheet_name in required_sheets:
        if sheet_name in output_structure.sheets:
            validation_result.correct_sheets.append(sheet_name)
        else:
            validation_result.missing_sheets.append(sheet_name)
    
    # 檢查欄位標題
    for sheet_name in output_structure.sheets:
        if sheet_name in standard_template.sheet_headers:
            expected_headers = standard_template.sheet_headers[sheet_name]
            actual_headers = output_structure.sheets[sheet_name].headers
            
            for header in expected_headers:
                if header in actual_headers:
                    validation_result.correct_headers.append(f"{sheet_name}.{header}")
                else:
                    validation_result.missing_headers.append(f"{sheet_name}.{header}")
    
    # 檢查格式樣式
    style_validation = self._validate_styles(output_file, standard_template)
    validation_result.style_compliance = style_validation
    
    return validation_result
```

### 3. 端到端驗證器 (EndToEndValidator)

```python
class EndToEndValidator:
    def run_complete_validation(self, test_files: List[str]) -> CompleteValidationResult:
        """執行完整的端到端驗證"""
        
        complete_result = CompleteValidationResult()
        
        for test_file in test_files:
            print(f"🔍 驗證檔案: {test_file}")
            
            # 1. 資料完整性驗證
            integrity_result = self.data_validator.validate_file_parsing(test_file)
            
            # 2. 執行完整轉換流程
            conversion_result = self._run_conversion_pipeline(test_file)
            
            # 3. 輸出正確性驗證
            if conversion_result.success:
                correctness_result = self.output_validator.validate_data_mapping(
                    test_file, 
                    conversion_result.output_file
                )
                format_result = self.output_validator.validate_output_format(
                    conversion_result.output_file
                )
            else:
                correctness_result = None
                format_result = None
            
            # 4. 效能監控
            performance_result = self._monitor_performance(test_file)
            
            # 5. 彙整結果
            file_result = FileValidationResult(
                file_path=test_file,
                integrity=integrity_result,
                conversion=conversion_result,
                correctness=correctness_result,
                format_compliance=format_result,
                performance=performance_result
            )
            
            complete_result.file_results.append(file_result)
        
        # 6. 生成總體評估
        complete_result.overall_assessment = self._generate_overall_assessment(
            complete_result.file_results
        )
        
        return complete_result
```

### 4. 測試資料管理器 (TestDataManager)

```python
class TestDataManager:
    def create_comprehensive_test_suite(self) -> TestSuite:
        """創建完整的測試資料集"""
        
        test_suite = TestSuite()
        
        # 1. 真實檔案樣本
        test_suite.real_files = self._collect_real_file_samples()
        
        # 2. 標準格式測試檔案
        test_suite.standard_format_files = self._create_standard_format_tests()
        
        # 3. 異常格式測試檔案
        test_suite.abnormal_format_files = self._create_abnormal_format_tests()
        
        # 4. 邊界條件測試檔案
        test_suite.boundary_test_files = self._create_boundary_tests()
        
        # 5. 效能測試檔案
        test_suite.performance_test_files = self._create_performance_tests()
        
        return test_suite
    
    def _create_real_excel_test_file(self, file_name: str, test_data: Dict[str, Any]) -> str:
        """創建真實的 Excel 測試檔案"""
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Border, Side
        
        workbook = openpyxl.Workbook()
        
        # 創建日報表工作表
        daily_sheet = workbook.active
        daily_sheet.title = "營造日報表"
        
        # 填入測試資料
        daily_sheet['A1'] = '填報日期'
        daily_sheet['B1'] = test_data.get('fill_date', '2025-01-03')
        daily_sheet['A2'] = '工程名稱'
        daily_sheet['B2'] = test_data.get('project_name', '測試建案')
        daily_sheet['A3'] = '工地負責人'
        daily_sheet['B3'] = test_data.get('responsible_person', '張三')
        daily_sheet['A4'] = '實際花費'
        daily_sheet['B4'] = test_data.get('actual_cost', 50000)
        
        # 設定樣式
        for row in range(1, 5):
            daily_sheet[f'A{row}'].font = Font(bold=True)
            daily_sheet[f'A{row}'].fill = PatternFill(
                start_color='E0E0E0', 
                end_color='E0E0E0', 
                fill_type='solid'
            )
        
        # 創建工作內容表格
        daily_sheet['A6'] = '工作項目'
        daily_sheet['B6'] = '進度'
        daily_sheet['C6'] = '備註'
        
        work_items = test_data.get('work_items', [
            {'item': '基礎開挖', 'progress': '80%', 'remarks': '進度正常'},
            {'item': '鋼筋綁紮', 'progress': '60%', 'remarks': '材料到位'}
        ])
        
        for i, item in enumerate(work_items, start=7):
            daily_sheet[f'A{i}'] = item['item']
            daily_sheet[f'B{i}'] = item['progress']
            daily_sheet[f'C{i}'] = item['remarks']
        
        # 儲存檔案
        file_path = f"test_data/{file_name}"
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        workbook.save(file_path)
        
        return file_path
```

## 實施計畫

### 階段 1: 基礎驗證框架建立
1. 實作 DataIntegrityValidator
2. 實作 OutputCorrectnessValidator
3. 建立基本測試資料集

### 階段 2: 端到端驗證系統
1. 實作 EndToEndValidator
2. 建立完整測試套件
3. 實作效能監控

### 階段 3: 自動化和報告系統
1. 實作 ValidationReportGenerator
2. 建立自動化測試流程
3. 實作可視化報告

### 階段 4: 持續改進機制
1. 建立基準測試資料庫
2. 實作回歸測試自動化
3. 建立效能趨勢監控

## 成功指標

1. **資料完整性**: 達到 99.9% 的資料正確讀取率
2. **輸出正確性**: 達到 100% 的關鍵欄位正確對應
3. **格式合規性**: 達到 100% 的監造標準格式符合度
4. **效能穩定性**: 單檔案處理時間穩定在 30 秒以內
5. **錯誤處理**: 100% 的異常情況都有適當處理和報告