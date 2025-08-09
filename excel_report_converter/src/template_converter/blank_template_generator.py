#!/usr/bin/env python3
"""
空白範本生成器 - 簡化版
"""

import openpyxl
from openpyxl.workbook import Workbook
from pathlib import Path

class BlankTemplateGenerator:
    def __init__(self):
        self.output_dir = Path("C:\\dev\\excel_report_converter\\output")
        self.output_dir.mkdir(exist_ok=True)

    def generate_template(self, template_spec: dict, output_filename: str) -> str:
        """Generates an Excel template based on the provided specification."""
        wb = Workbook()
        ws = wb.active
        ws.title = template_spec.get('template_type', 'Sheet1')

        # Set dimensions if specified
        total_rows = template_spec.get('structure', {}).get('total_rows', 10)
        total_cols = template_spec.get('structure', {}).get('total_cols', 10)

        # Populate fixed content
        for cell, value in template_spec.get('fixed_content', {}).items():
            ws[cell] = value

        # Populate dynamic fields with placeholders
        for cell, placeholder in template_spec.get('dynamic_fields', {}).items():
            ws[cell] = placeholder

        # Ensure the sheet has enough rows and columns
        for r in range(1, total_rows + 1):
            for c in range(1, total_cols + 1):
                # This loop ensures cells are created up to the specified dimensions
                # and can be used to apply default styles or borders if needed.
                _ = ws.cell(row=r, column=c)

        output_path = self.output_dir / output_filename
        wb.save(output_path)
        return str(output_path)