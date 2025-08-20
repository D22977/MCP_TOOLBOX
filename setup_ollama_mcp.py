#!/usr/bin/env python3
"""
Ollama MCP 子模組設置腳本
幫助用戶安裝和配置 Ollama 服務
"""

import os
import sys
import platform
import subprocess
import time

def check_ollama_installed():
    \"\"\"檢查是否已安裝 Ollama\"\"\"
    try:
        result = subprocess.run([\"ollama\", \"--version\"], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f\"✅ Ollama 已安裝: {result.stdout.strip()}\")
            return True
        else:
            print(\"❌ Ollama 未安裝或無法訪問\")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print(\"❌ Ollama 未安裝或無法訪問\")
        return False

def install_ollama_windows():
    \"\"\"在 Windows 上安裝 Ollama\"\"\"
    print(\"🌐 檢測到 Windows 系統\")
    print(\"💡 請手動下載並安裝 Ollama:\")
    print(\"   1. 訪問 https://ollama.com/download/OllamaSetup.exe\")
    print(\"   2. 下載安裝程序\")
    print(\"   3. 運行安裝程序並按照提示完成安裝\")
    print(\"   4. 重新啟動終端後再次運行此腳本\")

def install_ollama_macos():
    \"\"\"在 macOS 上安裝 Ollama\"\"\"
    print(\"🍎 檢測到 macOS 系統\")
    
    # 檢查是否安裝了 Homebrew
    try:
        subprocess.run([\"brew\", \"--version\"], 
                      capture_output=True, check=True)
        print(\"✅ 檢測到 Homebrew，使用 Homebrew 安裝 Ollama...\")
        result = subprocess.run([\"brew\", \"install\", \"ollama\"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(\"✅ Ollama 安裝成功!\")
            return True
        else:
            print(f\"❌ Homebrew 安裝失敗: {result.stderr}\")
            return False
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(\"💡 未檢測到 Homebrew，請手動安裝 Ollama:\")
        print(\"   1. 訪問 https://ollama.com\")
        print(\"   2. 點擊 'Download for Mac'\")
        print(\"   3. 下載並運行安裝程序\")

def install_ollama_linux():
    \"\"\"在 Linux 上安裝 Ollama\"\"\"
    print(\"🐧 檢測到 Linux 系統\")
    print(\"💡 使用官方安裝腳本安裝 Ollama...\")
    
    try:
        # 使用 curl 下載並運行安裝腳本
        result = subprocess.run(
            [\"curl\", \"-fsSL\", \"https://ollama.com/install.sh\", \"|\", \"sh\"],
            capture_output=True, text=True, shell=True
        )
        if result.returncode == 0:
            print(\"✅ Ollama 安裝成功!\")
            return True
        else:
            print(f\"❌ 安裝腳本執行失敗: {result.stderr}\")
            return False
    except Exception as e:
        print(f\"❌ 安裝過程中發生錯誤: {e}\")
        return False

def start_ollama_service():
    \"\"\"啟動 Ollama 服務\"\"\"
    print(\"🚀 啟動 Ollama 服務...\")
    try:
        # 在後台啟動 Ollama 服務
        subprocess.Popen([\"ollama\", \"serve\"], 
                        stdout=subprocess.DEVNULL, 
                        stderr=subprocess.DEVNULL)
        print(\"✅ Ollama 服務啟動命令已發送\")
        
        # 等待服務啟動
        print(\"⏳ 等待服務啟動 (最多30秒)...\")
        time.sleep(5)
        
        # 檢查服務是否運行
        for i in range(5):
            try:
                result = subprocess.run([\"ollama\", \"list\"], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    print(\"✅ Ollama 服務已啟動並運行\")
                    return True
            except:
                pass
            time.sleep(2)
        
        print(\"⚠️ Ollama 服務可能仍在啟動中，請稍後再試\")
        return True
    except Exception as e:
        print(f\"❌ 啟動 Ollama 服務時發生錯誤: {e}\")
        return False

def pull_default_model():
    \"\"\"拉取默認模型\"\"\"
    model = os.getenv(\"OLLAMA_MODEL\", \"llama3\")
    print(f\"📥 拉取默認模型: {model}\")
    
    try:
        print(f\"⏳ 正在拉取 {model} 模型，這可能需要一些時間...\")
        result = subprocess.run([\"ollama\", \"pull\", model], 
                              capture_output=True, text=True, timeout=300)
        if result.returncode == 0:
            print(f\"✅ {model} 模型拉取成功!\")
            return True
        else:
            print(f\"❌ 模型拉取失敗: {result.stderr}\")
            return False
    except subprocess.TimeoutExpired:
        print(\"⚠️ 模型拉取超時，但可能仍在後台進行\")
        return True
    except Exception as e:
        print(f\"❌ 模型拉取過程中發生錯誤: {e}\")
        return False

def main():
    \"\"\"主函數\"\"\"
    print(\"🔧 Ollama MCP 子模組設置助手\")
    print(\"=\" * 40)
    
    # 1. 檢查是否已安裝 Ollama
    if check_ollama_installed():
        print(\"\n✅ Ollama 已正確安裝!\")
    else:
        print(\"\n📥 正在安裝 Ollama...\")
        system = platform.system().lower()
        
        if system == \"windows\":
            install_ollama_windows()
            print(\"\n💡 請完成手動安裝後重新運行此腳本\")
            return
        elif system == \"darwin\":  # macOS
            if not install_ollama_macos():
                return
        elif system == \"linux\":
            if not install_ollama_linux():
                return
        else:
            print(f\"❌ 不支持的操作系統: {system}\")
            return
        
        # 重新檢查安裝
        if not check_ollama_installed():
            print(\"\n❌ Ollama 安裝失敗，請手動安裝後重試\")
            return
    
    # 2. 啟動 Ollama 服務
    print(\"\n🚀 啟動 Ollama 服務...\")
    if not start_ollama_service():
        print(\"❌ Ollama 服務啟動失敗\")
        return
    
    # 3. 拉取默認模型
    print(\"\n📥 拉取默認模型...\")
    if not pull_default_model():
        print(\"❌ 模型拉取失敗\")
        return
    
    # 4. 完成設置
    print(\"\n🎉 Ollama MCP 子模組設置完成!\")
    print(\"\n💡 您現在可以:\")
    print(\"   1. 運行測試腳本: python test_ollama_mcp.py\")
    print(\"   2. 運行演示: python MCP_Toolbox/examples/ollama_mcp_demo.py\")
    print(\"   3. 在您的項目中使用 Ollama MCP 工具\")

if __name__ == \"__main__\":
    main()