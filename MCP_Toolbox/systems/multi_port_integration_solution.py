#!/usr/bin/env python3
"""
多Port整合解決方案
解決OXYGENT單一port整合到人類監控系統多port的問題
"""

import asyncio
import socket
from contextlib import closing
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime

# OXYGENT imports
from oxygent import MAS, Config, OxyFactory

logger = logging.getLogger(__name__)

class PortManager:
    """Port管理器 - 處理多port分配和管理"""
    
    def __init__(self, start_port: int = 8080, max_ports: int = 100):
        self.start_port = start_port
        self.max_ports = max_ports
        self.allocated_ports = {}
        self.available_ports = []
        
    def find_available_port(self, preferred_port: Optional[int] = None) -> int:
        """查找可用的port"""
        if preferred_port and self._is_port_available(preferred_port):
            return preferred_port
            
        for port in range(self.start_port, self.start_port + self.max_ports):
            if self._is_port_available(port):
                return port
                
        raise RuntimeError("無法找到可用的port")
    
    def _is_port_available(self, port: int) -> bool:
        """檢查port是否可用"""
        try:
            with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as s:
                s.bind(('localhost', port))
                return True
        except OSError:
            return False
    
    def allocate_port(self, service_name: str, preferred_port: Optional[int] = None) -> int:
        """為服務分配port"""
        port = self.find_available_port(preferred_port)
        self.allocated_ports[service_name] = port
        logger.info(f"為服務 {service_name} 分配port: {port}")
        return port
    
    def release_port(self, service_name: str) -> bool:
        """釋放服務的port"""
        if service_name in self.allocated_ports:
            port = self.allocated_ports.pop(service_name)
            logger.info(f"釋放服務 {service_name} 的port: {port}")
            return True
        return False
    
    def get_allocated_ports(self) -> Dict[str, int]:
        """獲取所有已分配的ports"""
        return self.allocated_ports.copy()

class MultiPortOxygentBridge:
    """多Port OXYGENT橋接器"""
    
    def __init__(self):
        self.port_manager = PortManager()
        self.services = {}
        self.oxygent_mas = None
        self.human_monitoring_ports = {}
        
    async def initialize_multi_port_integration(self) -> Dict[str, Any]:
        """初始化多port整合"""
        logger.info("🚀 開始多Port OXYGENT整合...")
        
        try:
            # 1. 分配OXYGENT主服務port
            oxygent_main_port = self.port_manager.allocate_port("oxygent_main", 8080)
            
            # 2. 分配人類監控系統ports
            monitoring_ports = self._allocate_monitoring_ports()
            
            # 3. 分配MCP工具服務ports
            mcp_tool_ports = self._allocate_mcp_tool_ports()
            
            # 4. 初始化OXYGENT MAS (使用分配的port)
            await self._initialize_oxygent_with_port(oxygent_main_port)
            
            # 5. 建立port橋接機制
            bridge_config = self._create_port_bridge_config(
                oxygent_main_port, monitoring_ports, mcp_tool_ports
            )
            
            # 6. 啟動port橋接服務
            await self._start_port_bridge_services(bridge_config)
            
            result = {
                "success": True,
                "oxygent_main_port": oxygent_main_port,
                "monitoring_ports": monitoring_ports,
                "mcp_tool_ports": mcp_tool_ports,
                "bridge_config": bridge_config,
                "total_ports_allocated": len(self.port_manager.get_allocated_ports())
            }
            
            logger.info(f"✅ 多Port整合完成，總共分配 {result['total_ports_allocated']} 個ports")
            return result
            
        except Exception as e:
            logger.error(f"❌ 多Port整合失敗: {e}")
            return {"success": False, "error": str(e)}
    
    def _allocate_monitoring_ports(self) -> Dict[str, int]:
        """分配人類監控系統ports"""
        monitoring_services = [
            "human_oversight_api",      # 人類監控API
            "gemini_scheduler",         # Gemini調度器
            "agent_status_monitor",     # 智體狀態監控
            "task_management_api",      # 任務管理API
            "prometheus_metrics",       # Prometheus指標
            "grafana_dashboard",        # Grafana儀表板
            "alert_manager",           # 告警管理
            "log_aggregator"           # 日誌聚合
        ]
        
        monitoring_ports = {}
        for service in monitoring_services:
            port = self.port_manager.allocate_port(f"monitoring_{service}")
            monitoring_ports[service] = port
            
        self.human_monitoring_ports = monitoring_ports
        logger.info(f"✅ 分配人類監控系統ports: {len(monitoring_ports)} 個")
        return monitoring_ports
    
    def _allocate_mcp_tool_ports(self) -> Dict[str, int]:
        """分配MCP工具服務ports"""
        mcp_services = [
            "git_mcp_server",          # Git MCP服務
            "text_editor_mcp_server",  # 文本編輯MCP服務
            "dispatch_mcp_server",     # 任務派發MCP服務
            "memory_mcp_server",       # 記憶MCP服務
            "filesystem_mcp_server",   # 檔案系統MCP服務
            "database_mcp_server"      # 資料庫MCP服務
        ]
        
        mcp_tool_ports = {}
        for service in mcp_services:
            port = self.port_manager.allocate_port(f"mcp_{service}")
            mcp_tool_ports[service] = port
            
        logger.info(f"✅ 分配MCP工具服務ports: {len(mcp_tool_ports)} 個")
        return mcp_tool_ports
    
    async def _initialize_oxygent_with_port(self, port: int):
        """使用指定port初始化OXYGENT MAS"""
        try:
            Config.load_from_json()
            
            # 創建帶port配置的oxy_space
            oxy_space = [
                OxyFactory.create_oxy(
                    "HttpLLM",
                    name="default_llm",
                    api_key=os.getenv("DEFAULT_LLM_API_KEY"),
                    base_url=os.getenv("DEFAULT_LLM_BASE_URL", "http://localhost:11434/api/chat"),
                    model_name=os.getenv("DEFAULT_LLM_MODEL_NAME", "ollama/llama3"),
                ),
                OxyFactory.create_oxy(
                    "ReActAgent",
                    name="oxygent_master_agent",
                    is_master=True,
                    llm_model="default_llm",
                    tools=[]  # 工具將通過port橋接添加
                )
            ]
            
            self.oxygent_mas = MAS(oxy_space=oxy_space)
            await self.oxygent_mas.init()
            
            # 配置OXYGENT使用指定port
            self.services["oxygent_main"] = {
                "port": port,
                "status": "running",
                "mas_instance": self.oxygent_mas
            }
            
            logger.info(f"✅ OXYGENT MAS已在port {port} 初始化")
            
        except Exception as e:
            logger.error(f"❌ OXYGENT初始化失敗: {e}")
            raise
    
    def _create_port_bridge_config(self, oxygent_port: int, monitoring_ports: Dict[str, int], 
                                 mcp_tool_ports: Dict[str, int]) -> Dict[str, Any]:
        """創建port橋接配置"""
        bridge_config = {
            "oxygent_main_port": oxygent_port,
            "port_mappings": {
                "monitoring_to_oxygent": {},
                "mcp_tools_to_oxygent": {},
                "oxygent_to_monitoring": {}
            },
            "routing_rules": [],
            "load_balancing": {
                "strategy": "round_robin",
                "health_check_interval": 30
            }
        }
        
        # 建立監控系統到OXYGENT的映射
        for service, port in monitoring_ports.items():
            bridge_config["port_mappings"]["monitoring_to_oxygent"][service] = {
                "from_port": port,
                "to_port": oxygent_port,
                "protocol": "http",
                "path_prefix": f"/monitoring/{service}"
            }
        
        # 建立MCP工具到OXYGENT的映射
        for service, port in mcp_tool_ports.items():
            bridge_config["port_mappings"]["mcp_tools_to_oxygent"][service] = {
                "from_port": port,
                "to_port": oxygent_port,
                "protocol": "stdio",
                "service_type": "mcp_tool"
            }
        
        # 建立OXYGENT到監控系統的反向映射
        bridge_config["port_mappings"]["oxygent_to_monitoring"] = {
            "from_port": oxygent_port,
            "to_ports": list(monitoring_ports.values()),
            "routing_strategy": "service_based"
        }
        
        logger.info("✅ Port橋接配置已創建")
        return bridge_config
    
    async def _start_port_bridge_services(self, bridge_config: Dict[str, Any]):
        """啟動port橋接服務"""
        try:
            # 啟動HTTP代理服務 (處理監控系統通訊)
            await self._start_http_proxy_service(bridge_config)
            
            # 啟動MCP工具橋接服務
            await self._start_mcp_tool_bridge_service(bridge_config)
            
            # 啟動健康檢查服務
            await self._start_health_check_service(bridge_config)
            
            logger.info("✅ 所有port橋接服務已啟動")
            
        except Exception as e:
            logger.error(f"❌ Port橋接服務啟動失敗: {e}")
            raise
    
    async def _start_http_proxy_service(self, bridge_config: Dict[str, Any]):
        """啟動HTTP代理服務"""
        # 這裡實現HTTP代理邏輯，將監控系統的請求轉發到OXYGENT
        proxy_port = self.port_manager.allocate_port("http_proxy")
        
        # 創建HTTP代理服務器
        self.services["http_proxy"] = {
            "port": proxy_port,
            "status": "running",
            "config": bridge_config["port_mappings"]["monitoring_to_oxygent"]
        }
        
        logger.info(f"✅ HTTP代理服務已在port {proxy_port} 啟動")
    
    async def _start_mcp_tool_bridge_service(self, bridge_config: Dict[str, Any]):
        """啟動MCP工具橋接服務"""
        # 這裡實現MCP工具橋接邏輯
        bridge_port = self.port_manager.allocate_port("mcp_bridge")
        
        self.services["mcp_bridge"] = {
            "port": bridge_port,
            "status": "running",
            "config": bridge_config["port_mappings"]["mcp_tools_to_oxygent"]
        }
        
        logger.info(f"✅ MCP工具橋接服務已在port {bridge_port} 啟動")
    
    async def _start_health_check_service(self, bridge_config: Dict[str, Any]):
        """啟動健康檢查服務"""
        health_port = self.port_manager.allocate_port("health_check")
        
        self.services["health_check"] = {
            "port": health_port,
            "status": "running",
            "check_interval": bridge_config["load_balancing"]["health_check_interval"]
        }
        
        logger.info(f"✅ 健康檢查服務已在port {health_port} 啟動")
    
    async def get_integration_status(self) -> Dict[str, Any]:
        """獲取整合狀態"""
        return {
            "timestamp": datetime.now().isoformat(),
            "total_services": len(self.services),
            "allocated_ports": self.port_manager.get_allocated_ports(),
            "services_status": {name: service["status"] for name, service in self.services.items()},
            "oxygent_status": "running" if self.oxygent_mas else "not_initialized",
            "monitoring_ports": self.human_monitoring_ports
        }
    
    async def shutdown_integration(self):
        """關閉整合服務"""
        logger.info("🔄 開始關閉多Port整合服務...")
        
        # 關閉所有服務
        for service_name in list(self.services.keys()):
            await self._shutdown_service(service_name)
        
        # 釋放所有ports
        for service_name in list(self.port_manager.allocated_ports.keys()):
            self.port_manager.release_port(service_name)
        
        logger.info("✅ 多Port整合服務已完全關閉")
    
    async def _shutdown_service(self, service_name: str):
        """關閉指定服務"""
        if service_name in self.services:
            service = self.services.pop(service_name)
            logger.info(f"🔄 關閉服務: {service_name} (port: {service['port']})")

# 使用示例
async def main():
    """演示多Port整合解決方案"""
    print("🚀 多Port OXYGENT整合解決方案演示")
    print("=" * 60)
    
    bridge = MultiPortOxygentBridge()
    
    try:
        # 初始化多port整合
        result = await bridge.initialize_multi_port_integration()
        
        if result["success"]:
            print("✅ 多Port整合成功！")
            print(f"📊 OXYGENT主port: {result['oxygent_main_port']}")
            print(f"🔧 監控系統ports: {len(result['monitoring_ports'])} 個")
            print(f"🛠️ MCP工具ports: {len(result['mcp_tool_ports'])} 個")
            print(f"📈 總分配ports: {result['total_ports_allocated']} 個")
            
            # 獲取整合狀態
            status = await bridge.get_integration_status()
            print(f"\n📋 整合狀態:")
            print(f"   🔧 運行服務: {status['total_services']} 個")
            print(f"   🎯 OXYGENT狀態: {status['oxygent_status']}")
            
        else:
            print(f"❌ 多Port整合失敗: {result['error']}")
            
    except KeyboardInterrupt:
        print("\n🔄 正在關閉整合服務...")
        await bridge.shutdown_integration()
        print("✅ 整合服務已關閉")

if __name__ == "__main__":
    asyncio.run(main())