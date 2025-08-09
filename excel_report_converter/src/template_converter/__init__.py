#!/usr/bin/env python3
"""
Template-Based Converter Package
基於範本的高效轉換器
"""

from .core_converter import TemplateBasedConverter
from .data_models import ContentAnalysis, TemplateSpec, ConversionResult
from .fixed_content_analyzer import FixedContentAnalyzer
from .blank_template_generator import BlankTemplateGenerator
from .template_filler import TemplateFiller

__version__ = "1.0.0"
__author__ = "Kiro AI Assistant"

__all__ = [
    'TemplateBasedConverter',
    'ContentAnalysis', 
    'TemplateSpec',
    'ConversionResult',
    'FixedContentAnalyzer',
    'BlankTemplateGenerator',
    'TemplateFiller'
]