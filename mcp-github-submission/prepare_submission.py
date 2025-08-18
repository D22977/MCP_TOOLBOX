#!/usr/bin/env python3
"""
MCP GitHub Submission Preparation Tool
Prepares the MCP Toolbox for submission to GitHub
"""

import os
import sys
import shutil
from pathlib import Path

def main():
    """Main function to prepare MCP Toolbox for GitHub submission"""
    print("🔧 Preparing MCP Toolbox for GitHub submission...")
    
    # Define source and destination paths
    source_path = Path("C:/dev/MCP_Toolbox")
    dest_path = Path("C:/dev/mcp-github-submission/MCP_Toolbox")
    
    # Check if source exists
    if not source_path.exists():
        print(f"❌ Source directory does not exist: {source_path}")
        return 1
    
    # Remove destination if it exists
    if dest_path.exists():
        shutil.rmtree(dest_path)
        print(f"🗑️ Removed existing destination directory: {dest_path}")
    
    # Copy source to destination
    try:
        shutil.copytree(source_path, dest_path)
        print(f"✅ Copied MCP_Toolbox to: {dest_path}")
    except Exception as e:
        print(f"❌ Failed to copy MCP_Toolbox: {e}")
        return 1
    
    # Create necessary files for GitHub submission
    try:
        # Create LICENSE file
        license_content = """MIT License

Copyright (c) 2025 MCP Toolbox Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE."""
        
        with open(dest_path / "LICENSE", "w", encoding="utf-8") as f:
            f.write(license_content)
        print("📜 Created LICENSE file")
        
        # Create .gitignore file
        gitignore_content = """# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# C extensions
*.so

# Distribution / packaging
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# PyInstaller
#  Usually these files are written by a python script from a template
#  before PyInstaller builds the exe, so as to inject date/other infos into it.
*.manifest
*.spec

# Installer logs
pip-log.txt
pip-delete-this-directory.txt

# Unit test / coverage reports
htmlcov/
.tox/
.nox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.py,cover
.hypothesis/
.pytest_cache/
cover/

# Translations
*.mo
*.pot

# Django stuff:
*.log
local_settings.py
db.sqlite3
db.sqlite3-journal

# Flask stuff:
instance/
.webassets-cache

# Scrapy stuff:
.scrapy

# Sphinx documentation
docs/_build/

# PyBuilder
.pybuilder/
target/

# Jupyter Notebook
.ipynb_checkpoints

# IPython
profile_default/
ipython_config.py

# pyenv
#   For a library or package, you might want to ignore these files since the code is
#   intended to run in multiple environments; otherwise, check them in:
.python-version

# pipenv
#   According to pypa/pipenv#598, it is recommended to include Pipfile.lock in version control.
#   However, in case of collaboration, if having platform-specific dependencies or dependencies
#   having no cross-platform support, pipenv may install dependencies that don't work, or not
#   install all needed dependencies.
#Pipfile.lock

# poetry
#   Similar to Pipfile.lock, it is generally recommended to include poetry.lock in version control.
#   This is especially recommended for binary packages to ensure reproducibility, and is more
#   commonly ignored for libraries.
#   https://python-poetry.org/docs/basic-usage/#commit-your-poetrylock-file-to-version-control
#poetry.lock

# pdm
#   Similar to Pipfile.lock, it is generally recommended to include pdm.lock in version control.
#pdm.lock
#   pdm stores project-wide configurations in .pdm.toml, but it is recommended to not include it
#   in version control.
#   https://pdm.fming.dev/#use-with-ide
.pdm.toml

# PEP 582; used by e.g. github.com/David-OConnor/pyflow and github.com/pdm-project/pdm
__pypackages__/

# Celery stuff
celerybeat-schedule
celerybeat.pid

# SageMath parsed files
*.sage.py

# Environments
.env
.venv
env/
venv/
ENV/
env.bak
venv.bak

# Spyder project settings
.spyderproject
.spyproject

# Rope project settings
.ropeproject

# mkdocs documentation
/site

# mypy
.mypy_cache/
.dmypy.json
dmypy.json

# Pyre type checker
.pyre/

# pytype static type analyzer
.pytype/

# Cython debug symbols
cython_debug/

# PyCharm
#  JetBrains specific template is maintained in a separate JetBrains.gitignore that can
#  be found at https://github.com/github/gitignore/blob/main/Global/JetBrains.gitignore
#  and can be added to the global gitignore or merged into this file.  For a more nuclear
#  option (not recommended) you can uncomment the following to ignore the entire idea folder.
#.idea/

# VS Code
.vscode/

# Temporary files
*.tmp
*.temp

# System files
.DS_Store
Thumbs.db

# Output directories
output/
dist/
build/

# Log files
*.log

# Local configuration files
*.local
config.local

# Backup files
*.bak
*.backup

# Temporary directories
temp/
tmp/

# IDE specific files
*.swp
*.swo

# Node.js
node_modules/

# Git submodules
.gitmodules
"""
        
        with open(dest_path / ".gitignore", "w", encoding="utf-8") as f:
            f.write(gitignore_content)
        print("🚫 Created .gitignore file")
        
        # Create requirements.txt file
        requirements_content = """# Python requirements for MCP Toolbox
aiohttp>=3.8.0
asyncio>=3.4.3
crewai>=0.1.0
json>=2.0.9
sqlite3>=2.6.0
"""
        
        with open(dest_path / "requirements.txt", "w", encoding="utf-8") as f:
            f.write(requirements_content)
        print("📦 Created requirements.txt file")
        
        print("🎉 MCP Toolbox preparation for GitHub submission completed!")
        return 0
        
    except Exception as e:
        print(f"❌ Failed to create necessary files: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())