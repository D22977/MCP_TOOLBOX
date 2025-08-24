#!/usr/bin/env python3
"""
\u6700\u7d42\u6e2c\u8a66\u8173\u672c - \u5617\u8a66\u555f\u52d5 BMAD API Service \u4e26\u6e2c\u8a66\u7aef\u9ede
\u6b64\u8173\u672c\u5df2\u8f49\u63db\u70ba\u6a19\u6e96\u7684 MCP \u5de5\u5177\uff0c\u7528\u65bc\u6e2c\u8a66 BMAD API Service\u3002
"""

import subprocess
import sys
import os
import time
import requests
from pathlib import Path

# \u6dfb\u52a0 MCP_Toolbox \u5230 Python \u8def\u5f91
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool

class BMADServiceTester(MCPStandardTool):
    """BMAD Service Tester\uff0c\u5be6\u73fe MCP \u6a19\u6e96\u5de5\u5177\u63a5\u53e3"""

    def __init__(self, name: str = "BMAD Service Tester", description: str = "\u5617\u8a66\u555f\u52d5 BMAD API Service \u4e26\u6e2c\u8a66\u7aef\u9ede", config: dict = None):
        """
        \u521d\u59cb\u5316\u5de5\u5177\u3002
        """
        super().__init__(name, description, config)
        self.service_process = None
        self.service_url = "http://localhost:3000"
        print(f"[TOOL] {self.name} \u5df2\u5275\u5efa")

    def initialize(self) -> bool:
        """
        \u521d\u59cb\u5316\u5de5\u5177\u3002\u5c0d\u65bc\u6b64\u5de5\u5177\uff0c\u521d\u59cb\u5316\u7e3d\u662f\u6210\u529f\u3002
        """
        if self.initialized:
            print(f"[TOOL] {self.name} \u5df2\u7d93\u521d\u59cb\u5316")
            return True
            
        self.initialized = True
        print(f"[TOOL] {self.name} \u521d\u59cb\u5316\u6210\u529f")
        return True

    def execute(self, task: str, params: dict = None) -> dict:
        """
        \u57f7\u884c\u5de5\u5177\u7684\u4e3b\u8981\u529f\u80fd\uff1a\u6e2c\u8a66 BMAD API Service\u3002
        
        \u53c3\u6578:
            task (str): \u8981\u57f7\u884c\u7684\u4efb\u52d9 (\u6b64\u5de5\u5177\u5ffd\u7565\u6b64\u53c3\u6578)\u3002
            params (dict, optional): \u57f7\u884c\u53c3\u6578\u3002
                
        \u8fd4\u56de:
            dict: \u5305\u542b\u64cd\u4f5c\u7d50\u679c\u7684\u5b57\u5178\u3002
        """
        if not self.initialized:
            return {"success": False, "error": "\u5de5\u5177\u5c1a\u672a\u521d\u59cb\u5316"}
            
        try:
            # \u5b9a\u7fa9\u670d\u52d9\u8def\u5f91
            service_path = Path(__file__).resolve().parent.parent.parent / "bmad-api-service"
            
            # \u6aa2\u67e5\u670d\u52d9\u76ee\u9304\u662f\u5426\u5b58\u5728
            if not service_path.exists():
                return {"success": False, "error": f"\u627e\u4e0d\u5230 BMAD API Service \u76ee\u9304: {service_path}"}
            
            # \u69cb\u9020\u555f\u52d5\u547d\u4ee4
            cmd = ["node", "server.js"]
            
            print(f"[TOOL] \u6e2c\u8a66 BMAD API Service...")
            print(f"[TOOL] \u670d\u52d9\u8def\u5f91: {service_path}")
            print(f"[TOOL] \u57f7\u884c\u547d\u4ee4: {' '.join(cmd)}")
            
            # \u555f\u52d5\u670d\u52d9
            self.service_process = subprocess.Popen(
                cmd,
                cwd=str(service_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # \u7b49\u5f85\u4e00\u6bb5\u6642\u9593\u4ee5\u8b93\u670d\u52d9\u555f\u52d5
            try:
                stdout, stderr = self.service_process.communicate(timeout=10)
                print(f"[TOOL] STDOUT\n{stdout}")
                if stderr:
                    print(f"[TOOL] STDERR\n{stderr}")
            except subprocess.TimeoutExpired:
                # \u5982\u679c\u8d85\u6642\uff0c\u8aaa\u660e\u670d\u52d9\u53ef\u80fd\u5df2\u5728\u904b\u884c
                print("[TOOL] \u670d\u52d9\u53ef\u80fd\u5df2\u5728\u904b\u884c\uff0c\u8acb\u6aa2\u67e5 http://localhost:3000/status")
                self.service_process.kill()
                
            # \u6e2c\u8a66\u7aef\u9ede
            self._test_endpoints()
            
            return {"success": True, "message": "BMAD API Service \u6e2c\u8a66\u5b8c\u6210"}
                
        except Exception as e:
            error_msg = f"\u6e2c\u8a66 BMAD API Service \u6642\u767c\u751f\u932f\u8aa4: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def _test_endpoints(self):
        """\u6e2c\u8a66 BMAD API Service \u7aef\u9ede"""
        print("[TOOL] === \u6e2c\u8a66 BMAD API Service \u7aef\u9ede ===")
        
        # 1. \u6e2c\u8a66 /status \u7aef\u9ede
        print("\n[TOOL] 1. \u6e2c\u8a66 /status \u7aef\u9ede")
        try:
            response = requests.get(f"{self.service_url}/status", timeout=5)
            if response.status_code == 200:
                result = response.json()
                print(f"[TOOL] /status \u56de\u61c9: {result}")
            else:
                print(f"[TOOL] /status \u8acb\u6c42\u5931\u6557: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"[TOOL] \u6e2c\u8a66 /status \u6642\u767c\u751f\u932f\u8aa4: {e}")
        
        # 2. \u6e2c\u8a66 /codebase/flatten \u7aef\u9ede
        print("\n[TOOL] 2. \u6e2c\u8a66 /codebase/flatten \u7aef\u9ede")
        try:
            response = requests.get(f"{self.service_url}/codebase/flatten", timeout=10)
            if response.status_code == 200:
                result = response.json()
                print(f"[TOOL] /codebase/flatten \u56de\u61c9: \u6210\u529f\u7372\u53d6\u4ee3\u78bc\u5eab\u6241\u5e73\u5316\u8868\u793a (\u9577\u5ea6: {len(result.get('flat_code', ''))} \u5b57\u7b26)")
            else:
                print(f"[TOOL] /codebase/flatten \u8acb\u6c42\u5931\u6557: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"[TOOL] \u6e2c\u8a66 /codebase/flatten \u6642\u767c\u751f\u932f\u8aa4: {e}")
        
        # 3. \u6e2c\u8a66 Agent dispatch \u4e0d\u4f7f\u7528 LLM
        print("\n[TOOL] 3. \u6e2c\u8a66 Agent dispatch (\u4e0d\u4f7f\u7528 LLM)")
        task = {
            "agentName": "BMAD_PM",
            "task": "\u5831\u544a\u7576\u524d\u4efb\u52d9\u7684\u9032\u5ea6\u548c\u72c0\u614b\u3002",
            "useLLM": False # \u95dc\u9375\uff1a\u4e0d\u4f7f\u7528 LLM
        }
        
        try:
            response = requests.post(f"{self.service_url}/agents/dispatch", json=task, timeout=10)
            if response.status_code == 200:
                result = response.json()
                print(f"[TOOL] Agent dispatch (\u7121 LLM) \u56de\u61c9: {result}")
            else:
                print(f"[TOOL] Agent dispatch (\u7121 LLM) \u8acb\u6c42\u5931\u6557: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"[TOOL] \u6e2c\u8a66 Agent dispatch (\u7121 LLM) \u6642\u767c\u751f\u932f\u8aa4: {e}")

    def cleanup(self) -> bool:
        """
        \u6e05\u7406\u5de5\u5177\u8cc7\u6e90\uff0c\u505c\u6b62\u670d\u52d9\u3002
        """
        if self.service_process and self.service_process.poll() is None:
            print(f"[TOOL] \u505c\u6b62 BMAD API Service...")
            self.service_process.terminate()
            try:
                self.service_process.wait(timeout=10)
                print(f"[TOOL] BMAD API Service \u5df2\u505c\u6b62")
            except subprocess.TimeoutExpired:
                self.service_process.kill()
                print(f"[TOOL] BMAD API Service \u5f37\u5236\u7d42\u6b62")
        
        self.initialized = False
        print(f"[TOOL] {self.name} \u8cc7\u6e90\u5df2\u6e05\u7406")
        return True

# \u70ba\u4e86\u517c\u5bb9\u6027\uff0c\u5275\u5efa\u4e00\u500b\u5168\u57df\u5be6\u4f8b (\u53ef\u9078)
bmad_service_tester = BMADServiceTester()

# \u6e2c\u8a66\u5165\u53e3\u9ede
if __name__ == "__main__":
    # \u50c5\u7528\u65bc\u7368\u7acb\u6e2c\u8a66\u6b64\u6a21\u7d44
    tester = BMADServiceTester()
    if tester.initialize():
        result = tester.execute("")
        print("\u6e2c\u8a66\u7d50\u679c:", result)
    else:
        print("\u5de5\u5177\u521d\u59cb\u5316\u5931\u6557")