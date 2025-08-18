#!/usr/bin/env python3
"""
\u6700\u7d42\u6e2c\u8a66\u8173\u672c - \u5617\u8a66\u555f\u52d5 BMAD API Service \u4e26\u6e2c\u8a66\u7aef\u9ede
"""

import subprocess
import sys
import os
import time
import requests
from pathlib import Path

def main():
    # \u5b9a\u7fa9\u670d\u52d9\u8def\u5f91
    service_path = Path(__file__).parent / "bmad-api-service"
    server_script = service_path / "server.js"
    
    # \u6aa2\u67e5\u670d\u52d9\u6587\u4ef6\u662f\u5426\u5b58\u5728
    if not service_path.exists():
        print(f"[ERROR] \u627e\u4e0d\u5230 BMAD API Service \u76ee\u9304: {service_path}")
        return 1
    
    if not server_script.exists():
        print(f"[ERROR] \u627e\u4e0d\u5230 server.js: {server_script}")
        return 1
    
    print(f"[START] \u6e2c\u8a66 BMAD API Service...")
    print(f"[PATH] \u670d\u52d9\u8def\u5f91: {service_path}")
    print(f"[FILE] \u670d\u52d9\u8173\u672c: {server_script}")
    
    # \u5617\u8a66\u555f\u52d5\u670d\u52d9
    try:
        print("[LAUNCH] \u555f\u52d5 BMAD API Service...")
        process = subprocess.Popen(
            ["node", "server.js"],
            cwd=str(service_path),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # \u7b49\u5f85\u670d\u52d9\u555f\u52d5
        time.sleep(5)
        
        # \u6aa2\u67e5\u9032\u7a0b\u662f\u5426\u4ecd\u5728\u904b\u884c
        if process.poll() is None:
            print("[STATUS] \u670d\u52d9\u9032\u7a0b\u6b63\u5728\u904b\u884c")
            
            # \u5617\u8a66\u8a2a\u554f\u72c0\u614b\u7aef\u9ede
            try:
                print("[TEST] \u6e2c\u8a66\u72c0\u614b\u7aef\u9ede http://localhost:3000/status...")
                response = requests.get("http://localhost:3000/status", timeout=10)
                if response.status_code == 200:
                    print("[SUCCESS] \u72c0\u614b\u7aef\u9ede\u8a2a\u554f\u6210\u529f!")
                    print(f"[RESPONSE] {response.json()}")
                else:
                    print(f"[ERROR] \u72c0\u614b\u7aef\u9ede\u8fd4\u56de\u932f\u8aa4\u72c0\u614b\u78bc: {response.status_code}")
            except requests.exceptions.RequestException as e:
                print(f"[ERROR] \u7121\u6cd5\u8a2a\u554f\u72c0\u614b\u7aef\u9ede: {e}")
            
            # \u7d42\u6b62\u9032\u7a0b
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            
            print("[STOP] \u670d\u52d9\u5df2\u505c\u6b62")
        else:
            # \u7372\u53d6\u932f\u8aa4\u8f38\u51fa
            stdout, stderr = process.communicate()
            print(f"[ERROR] \u670d\u52d9\u555f\u52d5\u5931\u6557\uff0c\u9000\u51fa\u78bc: {process.returncode}")
            if stdout:
                print(f"[STDOUT]\n{stdout}")
            if stderr:
                print(f"[STDERR]\n{stderr}")
            
    except Exception as e:
        print(f"[ERROR] \u57f7\u884c\u904e\u7a0b\u4e2d\u767c\u751f\u932f\u8aa4: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())