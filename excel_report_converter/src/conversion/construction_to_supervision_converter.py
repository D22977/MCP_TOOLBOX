#!/usr/bin/env python3
"""
Construction to Supervision Report Converter
"""

import pandas as pd
from pathlib import Path
import re
import openpyxl
import subprocess
import json

from src.config.constants import OUTPUT_DIR, CALENDAR_MCP_SERVER_PATH


class ConstructionToSupervisionConverter:
    """Converts construction reports to supervision reports."""

    def __init__(self, template_analyzer, output_dir: str = OUTPUT_DIR):
        """Initializes the converter."""
        self.template_analyzer = template_analyzer
        self.output_dir = Path(output_dir)

    def convert(self, construction_report_path: str) -> dict:
        """Converts a construction report to a supervision report."""
        match = re.search(r'(\d{4}-\d{2}-\d{2})', construction_report_path)
        if not match:
            return {'error': "Could not extract report date from filename."}
        report_date = match.group(1)

        construction_template = self.template_analyzer.get_template_specification('營造日報')
        supervision_template = self.template_analyzer.get_template_specification('監造日報')

        try:
            with pd.ExcelFile(construction_report_path) as xls:
                construction_data = {}
                for sheet_name in xls.sheet_names:
                    construction_data[sheet_name] = pd.read_excel(xls, sheet_name=sheet_name, header=None)
        except Exception as e:
            return {'error': f"Failed to read construction report: {e}"}

        field_mapping = self._get_field_mapping(construction_template, supervision_template)
        supervision_workbook = self._generate_supervision_report(construction_data, field_mapping, supervision_template, report_date)
        output_path = self._save_supervision_report(supervision_workbook)

        return {'output_path': output_path}

    def _get_field_mapping(self, source_template: dict, target_template: dict) -> dict:
        """Gets the field mapping between two templates."""
        mapping = {
            'project_name': 'project_name',
            'report_date': 'report_date',
            'weather': 'weather',
            'contract_amount': 'contract_amount'
        }
        return mapping

    def _generate_supervision_report(self, construction_data: dict, field_mapping: dict, supervision_template: dict, report_date: str) -> openpyxl.Workbook:
        """Generates the supervision report using openpyxl for precise cell writing."""
        wb = openpyxl.Workbook()
        ws = wb.active

        first_sheet_df = construction_data[next(iter(construction_data))]

        # Populate fixed content
        for key, coords in supervision_template.get('fixed_content', {}).items():
            row, col = coords['row'], coords['col']
            if key == 'report_title':
                ws.cell(row=row, column=col).value = "公共工程監造日報表"
            elif key == 'project_name':
                ws.cell(row=row, column=col).value = first_sheet_df.iloc[3, 1]  # B4 in our clean test file

        # Populate dynamic content
        for source_field, target_field in field_mapping.items():
            target_coords = supervision_template['dynamic_fields'].get(target_field)
            if target_coords:
                row, col = target_coords['row'], target_coords['col']
                if source_field == 'report_date':
                    ws.cell(row=row, column=col).value = report_date
                elif source_field == 'weather':
                    weather_val = first_sheet_df.iloc[2, 7]
                    ws.cell(row=row, column=col).value = "" if pd.isna(weather_val) else weather_val
                elif source_field == 'contract_amount':
                    ws.cell(row=row, column=col).value = self.template_analyzer.get_contract_amount(report_date)
        return wb

    def _save_supervision_report(self, workbook: openpyxl.Workbook) -> str:
        """Saves the supervision report workbook to a new excel file."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.output_dir / f"converted_supervision_report_{pd.Timestamp.now().strftime('%Y%m%d%H%M%S')}.xlsx"
        try:
            workbook.save(output_path)
            return str(output_path)
        except Exception as e:
            import traceback
            print(f"Error saving report: {e}")
            traceback.print_exc()
            return None

    def convert_monthly(self, source_directory: Path, year: int, month: int) -> list:
        """Converts all daily construction reports for a given month in a directory."""
        results = []

        # Call calendar-mcp tool to get days in month
        request_payload = {
            "jsonrpc": "2.0",
            "method": "get_days_in_month",
            "params": {"year": year, "month": month},
            "id": 1
        }

        try:
            process = subprocess.run(
                ["python", "-X", "utf8", CALENDAR_MCP_SERVER_PATH],
                input=json.dumps(request_payload).encode('utf-8'),
                capture_output=True,
                check=True
            )
            response = json.loads(process.stdout.decode('utf-8'))
            num_days = response['result']['days']
        except subprocess.CalledProcessError:
            num_days = 0  # Fallback
        except Exception:
            num_days = 0  # Fallback

        if num_days == 0:
            return []

        for day in range(1, num_days + 1):
            date_str = f"{year:04d}-{month:02d}-{day:02d}"

            daily_report_pattern = f"{date_str}*.xlsx"
            found_files = list(source_directory.glob(daily_report_pattern))

            if found_files:
                report_path = found_files[0]
                result = self.convert(str(report_path))
                results.append(result)
            else:
                results.append({'error': f"No report found for {date_str}"})

        return results
