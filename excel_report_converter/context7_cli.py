#!/usr/bin/env python3
"""
Context7 CLI 工具
提供命令行接口來使用 Context7 服務
"""

import sys
import argparse
from pathlib import Path

# 添加路徑
sys.path.append('src')
from mcp_integration.context7_service import Context7Service

def main():
    """主函數"""
    parser = argparse.ArgumentParser(description='Context7 MCP 服務 CLI 工具')
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 狀態命令
    status_parser = subparsers.add_parser('status', help='檢查服務狀態')
    
    # 文檔命令
    doc_parser = subparsers.add_parser('doc', help='獲取代碼文檔')
    doc_parser.add_argument('file_path', help='文件路徑')
    
    # 分析命令
    analyze_parser = subparsers.add_parser('analyze', help='分析代碼結構')
    analyze_parser.add_argument('module_name', help='模組名稱')
    
    # 搜索命令
    search_parser = subparsers.add_parser('search', help='搜索代碼')
    search_parser.add_argument('query', help='搜索查詢')
    
    # 概覽命令
    overview_parser = subparsers.add_parser('overview', help='獲取項目概覽')
    
    # 解釋命令
    explain_parser = subparsers.add_parser('explain', help='解釋函數')
    explain_parser.add_argument('function_name', help='函數名稱')
    explain_parser.add_argument('--file', help='文件路徑（可選）')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # 初始化 Context7 服務
    print("🔧 初始化 Context7 服務...")
    service = Context7Service()
    
    # 執行命令
    if args.command == 'status':
        status = service.get_service_status()
        print("📊 Context7 服務狀態:")
        for key, value in status.items():
            print(f"  {key}: {value}")
    
    elif args.command == 'doc':
        doc = service.get_code_documentation(args.file_path)
        if doc:
            print(f"📚 {doc.file_path} 的文檔:")
            print(f"  模組: {doc.module_name}")
            print(f"  函數數量: {len(doc.functions)}")
            print(f"  類別數量: {len(doc.classes)}")
            print(f"  依賴: {', '.join(doc.dependencies)}")
            print(f"  信心分數: {doc.confidence_score}")
        else:
            print("❌ 無法獲取文檔")
    
    elif args.command == 'analyze':
        analysis = service.analyze_code_structure(args.module_name)
        if analysis:
            print(f"🔍 {args.module_name} 的代碼分析:")
            print(f"  複雜度分數: {analysis.complexity_score}")
            print(f"  可維護性指數: {analysis.maintainability_index}")
            print(f"  文檔覆蓋率: {analysis.documentation_coverage}")
            print("  改進建議:")
            for suggestion in analysis.suggested_improvements:
                print(f"    - {suggestion}")
        else:
            print("❌ 無法分析代碼結構")
    
    elif args.command == 'search':
        results = service.search_code(args.query)
        if results:
            print(f"🔍 搜索 '{args.query}' 的結果:")
            for i, result in enumerate(results, 1):
                print(f"  {i}. {result['file_path']}:{result['line_number']}")
                print(f"     {result['context']}")
                print(f"     相關性: {result['relevance_score']}")
        else:
            print("❌ 沒有找到搜索結果")
    
    elif args.command == 'overview':
        overview = service.get_project_overview()
        if overview:
            print("📊 項目概覽:")
            for key, value in overview.items():
                if isinstance(value, list):
                    print(f"  {key}: {', '.join(map(str, value))}")
                else:
                    print(f"  {key}: {value}")
        else:
            print("❌ 無法獲取項目概覽")
    
    elif args.command == 'explain':
        explanation = service.explain_function(args.function_name, args.file)
        if explanation:
            print(f"📖 函數 {args.function_name} 的解釋:")
            print(explanation)
        else:
            print("❌ 無法解釋函數")

if __name__ == '__main__':
    main()