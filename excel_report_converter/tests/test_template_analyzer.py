#!/usr/bin/env python3
"""
Unit tests for TemplateAnalyzer.
"""

import unittest
import sys
sys.path.append('C:\\dev\\excel_report_converter')

from src.analysis.template_analyzer import TemplateAnalyzer

class TestTemplateAnalyzer(unittest.TestCase):
    """Tests for TemplateAnalyzer."""

    def setUp(self):
        """Set up the test case."""
        self.analyzer = TemplateAnalyzer()

    def test_load_contract_changes(self):
        """Test that contract changes are loaded correctly."""
        self.assertGreater(len(self.analyzer.contract_changes), 0)
        # Check that the changes are sorted by date
        for i in range(len(self.analyzer.contract_changes) - 1):
            self.assertLessEqual(self.analyzer.contract_changes[i][0], self.analyzer.contract_changes[i+1][0])

    def test_get_contract_amount(self):
        """Test that the correct contract amount is returned for a given date."""
        self.assertEqual(self.analyzer.get_contract_amount('113/3/26'), 0)
        self.assertEqual(self.analyzer.get_contract_amount('113/3/27'), 259055906)
        self.assertEqual(self.analyzer.get_contract_amount('114/05/19'), 259055906)
        self.assertEqual(self.analyzer.get_contract_amount('114/05/20'), 259250000)

if __name__ == '__main__':
    unittest.main()
