import os
import sys

# 添加當前目錄到Python路徑
sys.path.insert(0, '.')

# 設置環境變量以解決編碼問題
os.environ['PYTHONIOENCODING'] = 'utf-8'

# 如果在 Windows 上運行，設置控制台編碼
if sys.platform == 'win32':
    try:
        # 設置標準輸出和錯誤輸出的編碼
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
        if hasattr(sys.stderr, 'reconfigure'):
            sys.stderr.reconfigure(encoding='utf-8')
    except Exception as e:
        # 如果 reconfigure 不可用，則嘗試其他方法
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 導入主要模塊
from MCP_Toolbox.systems.oxygent_mcp_integration_system import main
import asyncio

if __name__ == "__main__":
    # 運行主函數
    asyncio.run(main())