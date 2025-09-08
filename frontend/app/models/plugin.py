from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class PluginInfo(BaseModel):
    name: str
    version: str
    filename: str
    size: int
    last_modified: datetime
    etag: str
    description: Optional[str] = ""
    category: Optional[str] = ""
    icon_url: Optional[str] = None

class PluginMetadata(BaseModel):
    meta_version: str
    name: str
    category: str
    description: str = ""
    icon: str = ""
    metadata_path: str
    labels: Dict[str, Any] = {}
    config_schema: Dict[str, Any] = {}
    package_info: Dict[str, str] = {}
    tools: Dict[str, Any] = {}

class InstallRequest(BaseModel):
    uri: str
    filename: str
    force: bool = True

class InstallStatus(BaseModel):
    job_id: str
    status: str
    reason: Optional[str] = None
    progress: int = 0

class SystemStatus(BaseModel):
    api_status: str
    redis_status: str
    plugin_count: int
    installed_plugins: List[str]
    last_check: datetime