from typing import Optional, List, Dict, Any
from pydantic import BaseModel

class MinIOPluginResponse(BaseModel):
    plugins: List[Dict[str, Any]]
    total: int

class PluginInstallRequest(BaseModel):
    filename: str
    force: bool = True

class BatchInstallRequest(BaseModel):
    plugins: List[str]
    force: bool = True

class PluginListResponse(BaseModel):
    available_plugins: List[Dict[str, Any]]
    installed_plugins: List[Dict[str, Any]]
    total_available: int
    total_installed: int