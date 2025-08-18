#!/usr/bin/env python3
"""
External MCP Servers Registry
- Loads external MCP servers configuration from MCP_Toolbox/data/external_mcp_servers.json
- Provides list and connection info for integration
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any, List

from src.config.constants import EXCEL_REPORT_CONVERTER_ROOT

CONFIG_PATH = EXCEL_REPORT_CONVERTER_ROOT / 'MCP_Toolbox' / 'data' / 'external_mcp_servers.json'

class ExternalMCPRegistry:
    def __init__(self, config_path: Path = CONFIG_PATH):
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self._servers: List[Dict[str, Any]] = []
        self.reload()

    def reload(self) -> None:
        if not self.config_path.exists():
            self._config = {"version": "1.0.0", "servers": []}
            self._servers = []
            return
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self._config = json.load(f)
            self._servers = self._config.get('servers', [])

    def list_servers(self, only_enabled: bool = True) -> List[Dict[str, Any]]:
        servers = self._servers
        if only_enabled:
            servers = [s for s in servers if s.get('enabled')]
        return servers

    def get_server(self, server_id: str) -> Dict[str, Any] | None:
        for s in self._servers:
            if s.get('id') == server_id:
                return s
        return None

    def enable(self, server_id: str, enabled: bool = True) -> bool:
        changed = False
        for s in self._servers:
            if s.get('id') == server_id:
                s['enabled'] = enabled
                changed = True
                break
        if changed:
            self._save()
        return changed

    def _save(self) -> None:
        self._config['servers'] = self._servers
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, ensure_ascii=False, indent=2)

if __name__ == '__main__':
    reg = ExternalMCPRegistry()
    print("Available external MCP servers (enabled):")
    for s in reg.list_servers():
        print(f"- {s['name']} ({s['id']}) -> {s['repo_url']}")
