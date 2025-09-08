from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from minio import Minio
from datetime import timedelta, datetime
import httpx
import json
import asyncio

from app.schemas.plugin import MinIOPluginResponse, PluginInstallRequest, BatchInstallRequest, PluginListResponse

router = APIRouter(prefix="/api/plugins", tags=["plugins"])

MINIO_CLIENT = Minio(
    "10.10.10.224:9000",
    access_key="minioadmin", 
    secret_key="minioadmin123",
    secure=False
)

BACKEND_URL = "http://localhost:8000"
MINIO_BUCKET = "cozeplugin"

@router.get("/minio/list", response_model=MinIOPluginResponse)
async def list_minio_plugins():
    """获取MinIO中的所有插件"""
    try:
        objects = MINIO_CLIENT.list_objects(MINIO_BUCKET)
        plugins = []
        
        for obj in objects:
            if obj.object_name.endswith('.whl'):
                plugin_info = {
                    "object_name": obj.object_name,
                    "size": obj.size,
                    "last_modified": obj.last_modified.isoformat() if obj.last_modified else None,
                    "etag": obj.etag,
                    "download_url": MINIO_CLIENT.presigned_get_object(
                        MINIO_BUCKET, 
                        obj.object_name, 
                        expires=timedelta(hours=1)
                    )
                }
                plugins.append(plugin_info)
        
        return MinIOPluginResponse(plugins=plugins, total=len(plugins))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取MinIO插件列表失败: {str(e)}")

@router.get("/installed/list", response_model=Dict[str, Any])
async def list_installed_plugins():
    """获取已安装的插件列表"""
    try:
        async with httpx.AsyncClient() as client:
            # 先检查API状态
            ping_resp = await client.get(f"{BACKEND_URL}/ping")
            if ping_resp.status_code != 200:
                raise HTTPException(status_code=503, detail="后端API不可用")
            
            # 这里需要调用实际的已安装插件接口
            # 由于后端API没有直接的列表接口，我们通过extensions目录推断
            return {
                "installed_plugins": [],
                "total": 0,
                "api_status": "online"
            }
            
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"连接后端API失败: {str(e)}")

@router.post("/install")
async def install_plugin(request: PluginInstallRequest):
    """安装单个插件"""
    try:
        # 从MinIO获取下载URL
        download_url = MINIO_CLIENT.presigned_get_object(
            MINIO_BUCKET,
            request.filename,
            expires=timedelta(hours=1)
        )
        
        # 调用后端安装接口
        install_data = {
            "uri": download_url,
            "filename": request.filename,
            "force": request.force
        }
        
        async with httpx.AsyncClient(timeout=300.0) as client:
            response = await client.post(
                f"{BACKEND_URL}/v1/InstallPackage",
                json=install_data
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"安装失败: {response.text}"
                )
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"安装插件失败: {str(e)}")

@router.post("/install/async")
async def install_plugin_async(request: PluginInstallRequest):
    """异步安装插件"""
    try:
        download_url = MINIO_CLIENT.presigned_get_object(
            MINIO_BUCKET,
            request.filename,
            expires=timedelta(hours=1)
        )
        
        install_data = {
            "uri": download_url,
            "filename": request.filename,
            "force": request.force
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{BACKEND_URL}/v1/InstallPackageAsync",
                json=install_data
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"异步安装失败: {response.text}"
                )
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"异步安装插件失败: {str(e)}")

@router.post("/install/batch")
async def batch_install_plugins(request: BatchInstallRequest):
    """批量安装插件"""
    try:
        results = []
        for filename in request.plugins:
            try:
                # 获取下载URL
                download_url = MINIO_CLIENT.presigned_get_object(
                    MINIO_BUCKET,
                    filename,
                    expires=timedelta(hours=1)
                )
                
                # 异步安装
                install_data = {
                    "uri": download_url,
                    "filename": filename,
                    "force": request.force
                }
                
                async with httpx.AsyncClient(timeout=60.0) as client:
                    response = await client.post(
                        f"{BACKEND_URL}/v1/InstallPackageAsync",
                        json=install_data
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        results.append({
                            "filename": filename,
                            "status": "started",
                            "job_id": result.get("data", {}).get("job_id"),
                            "message": "安装已启动"
                        })
                    else:
                        results.append({
                            "filename": filename,
                            "status": "failed",
                            "job_id": None,
                            "message": f"启动安装失败: {response.text}"
                        })
                        
            except Exception as e:
                results.append({
                    "filename": filename,
                    "status": "error", 
                    "job_id": None,
                    "message": f"处理失败: {str(e)}"
                })
        
        return {"results": results, "total": len(request.plugins)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"批量安装失败: {str(e)}")

@router.get("/install/status/{job_id}")
async def get_install_status(job_id: str):
    """获取安装状态"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BACKEND_URL}/v1/GetInstallPackageAsyncStatus",
                json={"job_id": job_id}
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"获取状态失败: {response.text}"
                )
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取安装状态失败: {str(e)}")

@router.post("/delete")
async def delete_plugin(pkg: str, version: str):
    """删除插件"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BACKEND_URL}/v1/DeletePackage",
                json={"pkg": pkg, "version": version}
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"删除失败: {response.text}"
                )
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除插件失败: {str(e)}")

@router.post("/metadata")
async def get_plugin_metadata(pkg: str, version: str):
    """获取插件元数据"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BACKEND_URL}/v1/GetPackageMetadata",
                json={"pkg": pkg, "version": version}
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"获取元数据失败: {response.text}"
                )
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取插件元数据失败: {str(e)}")

@router.get("/system/status")
async def get_system_status():
    """获取系统状态"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # 检查后端API状态
            try:
                ping_resp = await client.get(f"{BACKEND_URL}/ping")
                api_status = "online" if ping_resp.status_code == 200 else "offline"
            except:
                api_status = "offline"
            
            return {
                "api_status": api_status,
                "backend_url": BACKEND_URL,
                "minio_url": "10.10.10.224:9000",
                "timestamp": datetime.now().isoformat()
            }
            
    except Exception as e:
        return {
            "api_status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }