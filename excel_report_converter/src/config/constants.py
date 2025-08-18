from pathlib import Path

# Resolve the project root for excel_report_converter
# constants.py is located at excel_report_converter/src/config/constants.py
# parents[2] -> excel_report_converter directory
EXCEL_REPORT_CONVERTER_ROOT = Path(__file__).resolve().parents[2]

# Workspace root (the directory that contains excel_report_converter)
WORKSPACE_ROOT = EXCEL_REPORT_CONVERTER_ROOT.parent

# Single source of truth for the database path
DB_PATH = str(EXCEL_REPORT_CONVERTER_ROOT / "excel_reports.db")

# Common directories
TEMPLATES_DIR = str(EXCEL_REPORT_CONVERTER_ROOT / "templates")
OUTPUT_DIR = str(EXCEL_REPORT_CONVERTER_ROOT / "output")
FILE_CONVERT_DIR = str(EXCEL_REPORT_CONVERTER_ROOT / "file_convert")
TESTS_DIR = str(EXCEL_REPORT_CONVERTER_ROOT / "tests")
TEST_DATA_DIR = str(EXCEL_REPORT_CONVERTER_ROOT / "tests" / "test_data")
VALIDATION_RESULTS_DIR = str(EXCEL_REPORT_CONVERTER_ROOT / "output" / "validation_results")

# MCP Toolbox paths (prefer workspace-level MCP_Toolbox, fallback to project-embedded)
_mcp_root_candidates = [
    WORKSPACE_ROOT / "MCP_Toolbox",
    EXCEL_REPORT_CONVERTER_ROOT / "MCP_Toolbox",
]
for _cand in _mcp_root_candidates:
    if _cand.exists():
        MCP_TOOLBOX_ROOT = _cand
        break
else:
    # Default to workspace-level path (may not exist; callers should handle missing file gracefully)
    MCP_TOOLBOX_ROOT = WORKSPACE_ROOT / "MCP_Toolbox"

CALENDAR_MCP_SERVER_PATH = str(MCP_TOOLBOX_ROOT / "tools" / "calendar_mcp" / "calendar_mcp_server.py")
