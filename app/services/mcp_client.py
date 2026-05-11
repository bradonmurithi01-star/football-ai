import httpx
import json
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class MCPClient:
    def __init__(self, server_name: str):
        self.server_name = server_name
        if server_name == 'apifootball':
            self.base_url = "http://localhost:8001"
        elif server_name == 'sportmonks':
            self.base_url = "http://localhost:8002"
        elif server_name == 'weather':
            self.base_url = "http://localhost:8003"
        else:
            raise ValueError(f"Unknown server: {server_name}")
        
        self.client = httpx.Client(timeout=60.0)  # from 30.0
        logger.info(f"MCP Client initialized for {server_name} at {self.base_url}")
    
    def call_tool(self, tool_name: str, arguments: Dict = None) -> List[str]:
        """Call an MCP tool - using direct endpoint pattern"""
        try:
            # Use direct endpoint URL (not /call_tool)
            url = f"{self.base_url}/{tool_name}"
            logger.debug(f"Calling {url} with {arguments}")
            
            response = self.client.post(url, json=arguments or {})
            response.raise_for_status()
            data = response.json()
            
            # Return as list of strings for compatibility
            return [json.dumps(data)]
            
        except Exception as e:
            logger.error(f"MCP call failed: {url} - {e}")
            raise
