#!/usr/bin/env python3
"""
Construction to Supervision Report Converter
"""

import pandas as pd
from pathlib import Path
import re

class ConstructionToSupervisionConverter:
    """Converts construction reports to supervision reports."""

    def __init__(self, template_analyzer):
        self.template_analyzer = template_analyzer

    def convert(self, construction_report_path: str) -> dict:
        """Converts a construction report to a supervision report."""
        # Extract report date from filename
        match = re.search(r'(\d{4}-\d{2}-\d{2})', construction_report_path)
        if not match:
            return {'error': "Could not extract report date from filename."}
        report_date = match.group(1)

        # 1. Get the templates for both report types
        construction_template = self.template_analyzer.get_template_specification('營造日報')
        supervision_template = self.template_analyzer.get_template_specification('監造日報')

        # 2. Analyze the construction report
        try:
            xls = pd.ExcelFile(construction_report_path)
            construction_data = {}
            for sheet_name in xls.sheet_names:
                construction_data[sheet_name] = pd.read_excel(xls, sheet_name=sheet_name)
        except Exception as e:
            return {'error': f"Failed to read construction report: {e}"}

        # 3. Map the fields
        field_mapping = self._get_field_mapping(construction_template, supervision_template)

        # 4. Generate the supervision report
        supervision_report = self._generate_supervision_report(construction_data, field_mapping, supervision_template, report_date)

        # 5. Save the new report
        output_path = self._save_supervision_report(supervision_report)

        return {'output_path': output_path}

    def _get_field_mapping(self, source_template: dict, target_template: dict) -> dict:
        """Gets the field mapping between two templates."""
        # Hardcoded mapping based on observed report structures
        mapping = {
            'project_name': 'project_name',
            'report_date': 'report_date',
            'weather': 'weather',
            'contract_amount': 'contract_amount'
            # Add more mappings as needed
        }
        return mapping

    def _generate_supervision_report(self, construction_data: dict, field_mapping: dict, supervision_template: dict, report_date: str) -> pd.DataFrame:
        """Generates the supervision report from the construction data and field mapping."""
        # Create a new dataframe based on the supervision template
        supervision_df = pd.DataFrame(columns=range(supervision_template['structure']['total_cols']), index=range(supervision_template['structure']['total_rows']))

        # Populate the fixed content
        for key, coords in supervision_template.get('fixed_content', {}).items():
            row, col = coords['row'] - 1, coords['col'] - 1 # Directly convert to 0-based indices
            # Assuming fixed content values are directly available or can be derived
            if key == 'report_title':
                supervision_df.iat[row, col] = "公共工程監造日報表"
            elif key == 'project_name':
                # Assuming project name is in the first sheet of construction_data, cell B3
                # Need to get the actual value from construction_data based on its structure
                # For now, using a placeholder or a known cell from construction report
                supervision_df.iat[row, col] = construction_data[next(iter(construction_data))].iloc[2, 1] # Example: B3

        # Populate the dynamic content
        first_sheet_df = construction_data[next(iter(construction_data))] # Get the first sheet's dataframe

        for source_field, target_field in field_mapping.items():
            target_coords = supervision_template['dynamic_fields'].get(target_field)
            if target_coords:
                row, col = target_coords['row'] - 1, target_coords['col'] - 1 # Directly convert to 0-based indices
                if source_field == 'report_date':
                    supervision_df.iat[row, col] = report_date
                elif source_field == 'weather':
                    # Assuming weather is in construction_data, cell D4
                    supervision_df.iat[row, col] = first_sheet_df.iloc[3, 3] # Example: D4
                elif source_field == 'contract_amount':
                    supervision_df.iat[row, col] = self.template_analyzer.get_contract_amount(report_date)
                # Add more specific mappings for other dynamic fields as needed

        return supervision_df

    def _cell_to_indices(self, cell: str) -> tuple[int, int]:
        """Converts a cell string (e.g., 'A1') to row and column indices."""
        col_str = ''.join(filter(str.isalpha, cell))
        row_str = ''.join(filter(str.isdigit, cell))
        col = 0
        for char in col_str:
            col = col * 26 + (ord(char.upper()) - ord('A') + 1)
        return int(row_str) - 1, col - 1

    def _save_supervision_report(self, supervision_report: pd.DataFrame) -> str:
        """Saves the supervision report to a new excel file."""
        output_dir = Path(r"C:\dev\excel_report_converter\output")
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"converted_supervision_report_{pd.Timestamp.now().strftime('%Y%m%d%H%M%S')}.xlsx"
        print(f"Attempting to save report to: {output_path}")
        try:
            supervision_report.to_excel(output_path, index=False, header=False)
            print(f"Report successfully saved to: {output_path}")
            return str(output_path)
        except Exception as e:
            import traceback
            print(f"Error saving report: {e}")
            traceback.print_exc()
            return None
