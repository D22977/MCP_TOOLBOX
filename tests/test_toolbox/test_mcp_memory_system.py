#!/usr/bin/env python3
"""
MCPMemorySystem 單元測試 (TDD 實施)
使用 pytest 框架風格，但為簡化以原生 Python 腳本方式運行。
"""

import sys
import os
import json
import tempfile
from pathlib import Path

# 確保導入路徑正確
project_root = Path(__file__).resolve().parent.parent.parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

# 導入要測試的模組
from MCP_Toolbox.tools.mcp_memory_system import MCPMemorySystem

# --- 測試工具函數 ---

def assert_equal(actual, expected, message=""):
    """簡易斷言函數"""
    if actual != expected:
        raise AssertionError(f"斷言失敗: {message}。期望 {expected}，實際 {actual}")

def assert_true(condition, message=""):
    """簡易斷言函數"""
    if not condition:
        raise AssertionError(f"斷言失敗: {message}")

# --- MCPMemorySystem 單元測試 ---

def test_memory_system_initialization_success():
    """測試 MCPMemorySystem 初始化成功"""
    print("[UNIT] 測試 MCPMemorySystem 初始化成功...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        
        # 測試初始化
        success = memory_system.initialize()
        assert_true(success, "記憶系統初始化應成功")
        assert_true(memory_system.initialized, "initialized 屬性應為 True")
        
        # 測試重複初始化
        success = memory_system.initialize()
        assert_true(success, "重複初始化應成功")
        assert_true(memory_system.initialized, "initialized 屬性應仍為 True")
        
    print("[OK] MCPMemorySystem 初始化測試通過")

def test_memory_store_and_retrieve_basic():
    """測試 MCPMemorySystem 的基本儲存和檢索功能"""
    print("[UNIT] 測試 MCPMemorySystem 基本儲存和檢索...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 測試儲存
        store_result = memory_system.execute("store", {
            "category": "test",
            "key": "test_key",
            "value": {"data": "test_value"}
        })
        assert_equal(store_result["success"], True, "儲存記憶應成功")
        
        # 測試檢索
        retrieve_result = memory_system.execute("retrieve", {
            "category": "test",
            "key": "test_key"
        })
        assert_equal(retrieve_result["success"], True, "檢索記憶應成功")
        assert_equal(retrieve_result["data"]["data"], "test_value", "檢索到的值應與儲存的值一致")
        
    print("[OK] MCPMemorySystem 基本儲存和檢索測試通過")

def test_memory_store_with_metadata():
    """測試 MCPMemorySystem 儲存帶有元數據的記憶"""
    print("[UNIT] 測試 MCPMemorySystem 儲存帶有元數據...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 測試儲存帶元數據
        store_result = memory_system.execute("store", {
            "category": "user",
            "key": "preference",
            "value": "dark_mode",
            "metadata": {"ui": "theme"},
            "importance": 3
        })
        assert_equal(store_result["success"], True, "儲存帶元數據的記憶應成功")
        
        # 檢索並驗證元數據
        retrieve_result = memory_system.execute("retrieve", {
            "category": "user",
            "key": "preference"
        })
        assert_equal(retrieve_result["success"], True)
        assert_equal(retrieve_result["data"], "dark_mode")
        
        # 通過 list 或 search 來驗證元數據 (execute 不直接暴露 metadata，但底層方法有)
        # 我們可以間接測試：儲存後搜尋
        search_result = memory_system.execute("search", {
            "query": "user"
        })
        assert_equal(len(search_result["data"]), 1)
        # 檢查 metadata 是否包含我們儲存的內容
        found_memory = search_result["data"][0]
        assert_equal(found_memory["value"], "dark_mode")
        assert_equal(found_memory["metadata"].get("ui"), "theme")
        assert_equal(found_memory["metadata"].get("importance"), 3)
        
    print("[OK] MCPMemorySystem 儲存帶元數據測試通過")

def test_memory_retrieve_nonexistent():
    """測試 MCPMemorySystem 檢索不存在的記憶"""
    print("[UNIT] 測試 MCPMemorySystem 檢索不存在的記憶...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 測試檢索不存在的記憶
        retrieve_result = memory_system.execute("retrieve", {
            "category": "nonexistent",
            "key": "nonexistent_key"
        })
        assert_equal(retrieve_result["success"], True, "檢索不存在的記憶應返回 success=True")
        assert_equal(retrieve_result["data"], None, "檢索不存在的記憶應返回 None")
        
    print("[OK] MCPMemorySystem 檢索不存在記憶測試通過")

def test_memory_store_update_existing():
    """測試 MCPMemorySystem 更新已存在的記憶"""
    print("[UNIT] 測試 MCPMemorySystem 更新已存在的記憶...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 第一次儲存
        memory_system.execute("store", {
            "category": "config",
            "key": "version",
            "value": "1.0.0"
        })
        
        # 第二次儲存同一 key
        memory_system.execute("store", {
            "category": "config",
            "key": "version",
            "value": "2.0.0"
        })
        
        # 檢索驗證
        retrieve_result = memory_system.execute("retrieve", {
            "category": "config",
            "key": "version"
        })
        assert_equal(retrieve_result["data"], "2.0.0", "應檢索到更新後的值")
        
    print("[OK] MCPMemorySystem 更新已存在記憶測試通過")

def test_memory_search_by_query():
    """測試 MCPMemorySystem 根據查詢搜尋記憶"""
    print("[UNIT] 測試 MCPMemorySystem 根據查詢搜尋...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 儲存多條記憶
        memory_system.execute("store", {"category": "project", "key": "name", "value": "Test Project"})
        memory_system.execute("store", {"category": "project", "key": "version", "value": "1.0.0"})
        memory_system.execute("store", {"category": "user", "key": "name", "value": "Alice"})
        
        # 測試搜尋
        search_result = memory_system.execute("search", {"query": "project"})
        assert_equal(len(search_result["data"]), 2, "應搜尋到 2 條 project 相關的記憶")
        
        # 測試搜尋無結果
        search_result = memory_system.execute("search", {"query": "nonexistent"})
        assert_equal(len(search_result["data"]), 0, "搜尋不存在的內容應返回空列表")
        
    print("[OK] MCPMemorySystem 根據查詢搜尋測試通過")

def test_memory_search_with_importance_filter():
    """測試 MCPMemorySystem 根據重要性過濾搜尋結果"""
    print("[UNIT] 測試 MCPMemorySystem 根據重要性過濾搜尋...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 儲存不同 importance 的記憶
        memory_system.execute("store", {"category": "project", "key": "name", "value": "Test Project", "importance": 8})
        memory_system.execute("store", {"category": "project", "key": "version", "value": "1.0.0", "importance": 9})
        memory_system.execute("store", {"category": "user", "key": "preference", "value": "dark_mode", "importance": 3})
        
        # 測試帶重要性過濾的搜尋
        search_result = memory_system.execute("search", {"query": "project", "min_importance": 9})
        assert_equal(len(search_result["data"]), 1, "應搜尋到 1 條 importance >= 9 的記憶")
        assert_equal(search_result["data"][0]['value'], "1.0.0", "搜尋到的應是 version 記憶")
        
    print("[OK] MCPMemorySystem 根據重要性過濾搜尋測試通過")

def test_memory_list_all():
    """測試 MCPMemorySystem 列出所有記憶"""
    print("[UNIT] 測試 MCPMemorySystem 列出所有記憶...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 儲存多條記憶
        memory_system.execute("store", {"category": "project", "key": "name", "value": "Test Project"})
        memory_system.execute("store", {"category": "user", "key": "name", "value": "Alice"})
        
        # 測試列出所有
        list_result = memory_system.execute("list")
        assert_equal(list_result["success"], True)
        assert_equal(len(list_result["data"]), 2, "應列出 2 條記憶")
        
        # 驗證列出的條目不包含 value
        for item in list_result["data"]:
            assert_true("category" in item)
            assert_true("key" in item)
            assert_true("metadata" in item)
            assert_true("value" not in item, "列出的條目不應包含 value")
        
    print("[OK] MCPMemorySystem 列出所有記憶測試通過")

def test_memory_list_by_category():
    """測試 MCPMemorySystem 根據 category 列出記憶"""
    print("[UNIT] 測試 MCPMemorySystem 根據 category 列出記憶...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 儲存不同 category 的記憶
        memory_system.execute("store", {"category": "project", "key": "name", "value": "Test Project"})
        memory_system.execute("store", {"category": "user", "key": "name", "value": "Alice"})
        memory_system.execute("store", {"category": "project", "key": "version", "value": "1.0.0"})
        
        # 測試列出特定 category
        list_result = memory_system.execute("list", {"category": "project"})
        assert_equal(len(list_result["data"]), 2, "應列出 2 條 project category 的記憶")
        
        # 驗證所有列出的條目都是 project category
        for item in list_result["data"]:
            assert_equal(item["category"], "project")
        
    print("[OK] MCPMemorySystem 根據 category 列出記憶測試通過")

def test_memory_delete_existing():
    """測試 MCPMemorySystem 刪除存在的記憶"""
    print("[UNIT] 測試 MCPMemorySystem 刪除存在的記憶...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 儲存一條記憶
        memory_system.execute("store", {"category": "temp", "key": "temp_key", "value": "temp_value"})
        
        # 確認記憶存在
        retrieve_result = memory_system.execute("retrieve", {"category": "temp", "key": "temp_key"})
        assert_equal(retrieve_result["data"], "temp_value")
        
        # 刪除記憶
        delete_result = memory_system.execute("delete", {"category": "temp", "key": "temp_key"})
        assert_equal(delete_result["success"], True, "刪除記憶應成功")
        assert_equal(delete_result["message"], "記憶刪除成功")
        
        # 確認記憶已刪除
        retrieve_result = memory_system.execute("retrieve", {"category": "temp", "key": "temp_key"})
        assert_equal(retrieve_result["data"], None, "記憶應已被刪除")
        
    print("[OK] MCPMemorySystem 刪除存在的記憶測試通過")

def test_memory_delete_nonexistent():
    """測試 MCPMemorySystem 刪除不存在的記憶"""
    print("[UNIT] 測試 MCPMemorySystem 刪除不存在的記憶...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 刪除不存在的記憶
        delete_result = memory_system.execute("delete", {"category": "temp", "key": "non_existent_key"})
        assert_equal(delete_result["success"], False, "刪除不存在的記憶應返回 False")
        assert_equal(delete_result["message"], "記憶刪除失敗")
        
    print("[OK] MCPMemorySystem 刪除不存在記憶測試通過")

def test_memory_store_invalid_params():
    """測試 MCPMemorySystem 儲存時缺少必要參數"""
    print("[UNIT] 測試 MCPMemorySystem 儲存時缺少必要參數...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 缺少 category
        store_result = memory_system.execute("store", {
            "key": "test_key",
            "value": "test_value"
        })
        assert_equal(store_result["success"], False, "缺少 category 應導致儲存失敗")
        
        # 缺少 key
        store_result = memory_system.execute("store", {
            "category": "test",
            "value": "test_value"
        })
        assert_equal(store_result["success"], False, "缺少 key 應導致儲存失敗")
        
        # 缺少 value
        store_result = memory_system.execute("store", {
            "category": "test",
            "key": "test_key"
        })
        assert_equal(store_result["success"], False, "缺少 value 應導致儲存失敗")
        
    print("[OK] MCPMemorySystem 儲存缺少必要參數測試通過")

def test_memory_retrieve_invalid_params():
    """測試 MCPMemorySystem 檢索時缺少必要參數"""
    print("[UNIT] 測試 MCPMemorySystem 檢索時缺少必要參數...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 缺少 category
        retrieve_result = memory_system.execute("retrieve", {
            "key": "test_key"
        })
        assert_equal(retrieve_result["success"], False, "缺少 category 應導致檢索失敗")
        
        # 缺少 key
        retrieve_result = memory_system.execute("retrieve", {
            "category": "test"
        })
        assert_equal(retrieve_result["success"], False, "缺少 key 應導致檢索失敗")
        
    print("[OK] MCPMemorySystem 檢索缺少必要參數測試通過")

def test_memory_execute_invalid_task():
    """測試 MCPMemorySystem 執行不支援的任務"""
    print("[UNIT] 測試 MCPMemorySystem 執行不支援的任務...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        memory_system = MCPMemorySystem(config={"db_path": str(db_path)})
        assert_true(memory_system.initialize())
        
        # 執行不支援的任務
        result = memory_system.execute("invalid_task")
        assert_equal(result["success"], False, "執行不支援的任務應失敗")
        assert_true("不支援的任務: invalid_task" in result["error"])
        
    print("[OK] MCPMemorySystem 執行不支援任務測試通過")

# --- 主函數 (用於獨立運行) ---

def run_all_memory_tests():
    """運行所有 MCPMemorySystem 單元測試"""
    print("=== MCPMemorySystem 單元測試 (TDD 實施) ===")
    
    test_functions = [
        test_memory_system_initialization_success,
        test_memory_store_and_retrieve_basic,
        test_memory_store_with_metadata,
        test_memory_retrieve_nonexistent,
        test_memory_store_update_existing,
        test_memory_search_by_query,
        test_memory_search_with_importance_filter,
        test_memory_list_all,
        test_memory_list_by_category,
        test_memory_delete_existing,
        test_memory_delete_nonexistent,
        test_memory_store_invalid_params,
        test_memory_retrieve_invalid_params,
        test_memory_execute_invalid_task
    ]
    
    passed = 0
    failed = 0
    
    for test_func in test_functions:
        try:
            test_func()
            passed += 1
        except AssertionError as e:
            print(f"[FAIL] {test_func.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"[ERROR] {test_func.__name__} 執行錯誤: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print(f"\n[DONE] MCPMemorySystem 單元測試完成。通過: {passed}, 失敗: {failed}")
    return failed == 0

if __name__ == "__main__":
    success = run_all_memory_tests()
    sys.exit(0 if success else 1)