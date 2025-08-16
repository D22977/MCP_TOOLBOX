#!/usr/bin/env python3
"""
MCP 工具箱安裝腳本
"""

from setuptools import setup, find_packages
import os

# 讀取 README
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# 讀取需求
def read_requirements():
    requirements = []
    if os.path.exists("requirements.txt"):
        with open("requirements.txt", "r", encoding="utf-8") as f:
            requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    return requirements

setup(
    name="mcp-toolbox",
    version="2.0.0",
    author="Kiro AI Assistant",
    author_email="kiro@example.com",
    description="MCP 統一工具箱 - 強制 AI 使用 MCP 工具的管理系統",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/mcp-toolbox",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Systems Administration",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    entry_points={
        "console_scripts": [
            "mcp-toolbox=MCP_Toolbox.core.mcp_toolbox_manager:main",
        ],
    },
    include_package_data=True,
    package_data={
        "MCP_Toolbox": [
            "config/*.json",
            "docs/*.md",
        ],
    },
)