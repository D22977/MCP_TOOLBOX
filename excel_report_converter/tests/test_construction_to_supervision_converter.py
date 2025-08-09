#!/usr/bin/env python3
"""
Unit tests for ConstructionToSupervisionConverter.
"""

import unittest
import sys
sys.path.append(r'C:\dev\excel_report_converter')

from src.analysis.template_analyzer import TemplateAnalyzer
from src.conversion.construction_to_supervision_converter import ConstructionToSupervisionConverter

class TestConstructionToSupervisionConverter(unittest.TestCase):
    """Tests for ConstructionToSupervisionConverter."""

    def setUp(self):
        """Set up the test case."""
        self.analyzer = TemplateAnalyzer()
        self.converter = ConstructionToSupervisionConverter(self.analyzer)

    def test_convert(self):
        """Test the conversion process with a sample construction report."""
        # Use a sample construction report from the learned directory
        sample_report_path = r"C:\dev\excel_report_converter\file_convert\營造日周月報表\日報表\2024-01-01~2024-01-31(c)_海軍馬祖基地指揮部住辦大樓新建工程_日報表.xlsx"
        
        # Ensure the template analyzer has learned the templates
        self.analyzer.learn_from_directory(r"C:\dev\excel_report_converter\file_convert")

        # Perform the conversion
        result = self.converter.convert(sample_report_path)

        # Assertions
        self.assertTrue(result.get('output_path') is not None)
        self.assertTrue(Path(result['output_path']).exists())

        # Further assertions can be added here to verify content of the converted report
        # For example, open the converted Excel file and check specific cell values.
        # This would require more complex Excel reading logic in the test itself.
        print(f"Converted report saved to: {result['output_path']}")

if __name__ == '__main__':
    unittest.main()
