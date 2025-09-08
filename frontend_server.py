#!/usr/bin/env python3
"""
HiAgent插件管理前端服务器
集成MinIO插件管理功能
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from minio import Minio
from datetime import timedelta, datetime
import httpx
import requests
import asyncio
import json
import os
from concurrent.futures import ThreadPoolExecutor

app = FastAPI(title="HiAgent Plugin Frontend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MinIO配置
MINIO_CLIENT = Minio(
    "10.10.10.224:9000",
    access_key="minioadmin", 
    secret_key="minioadmin123",
    secure=False
)
BACKEND_URL = "http://localhost:8000"
MINIO_BUCKET = "cozeplugin"

# Pydantic模型
class InstallRequest(BaseModel):
    filename: str
    force: bool = True

class BatchInstallRequest(BaseModel):
    plugins: list[str]
    force: bool = True

# 静态文件路由
@app.get("/")
async def index():
    return FileResponse("frontend/templates/index.html", media_type="text/html")

@app.get("/plugins")
async def plugins_page():
    return FileResponse("frontend/templates/plugins.html", media_type="text/html")

@app.get("/install")
async def install_page():
    return FileResponse("frontend/templates/install.html", media_type="text/html")

@app.get("/monitor")
async def monitor_page():
    return FileResponse("frontend/templates/monitor.html", media_type="text/html")

@app.get("/static/{file_path:path}")
async def static_files(file_path: str):
    file_location = f"frontend/static/{file_path}"
    if os.path.exists(file_location):
        return FileResponse(file_location)
    return {"error": "File not found"}

# API路由
@app.get("/api/plugins/minio/list")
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
                    "etag": obj.etag
                }
                plugins.append(plugin_info)
        
        return {"plugins": plugins, "total": len(plugins)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取MinIO插件列表失败: {str(e)}")

@app.get("/api/plugins/minio/download-url/{filename}")
async def get_plugin_download_url(filename: str):
    """获取插件的实时下载链接"""
    try:
        download_url = MINIO_CLIENT.presigned_get_object(
            MINIO_BUCKET,
            filename,
            expires=timedelta(hours=1)
        )
        return {"download_url": download_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取下载链接失败: {str(e)}")

@app.post("/api/plugins/install")
async def install_plugin(request: InstallRequest):
    """安装单个插件（前端接口，调用后端同步API）"""
    return await install_plugin_async(request)

@app.post("/api/plugins/install/async")
async def install_plugin_async(request: InstallRequest):
    """安装单个插件（实际调用后端同步API）"""
    try:
        filename = request.filename
        force = request.force
        print(f"[INFO] 安装插件请求: filename={filename}, force={force}")
        
        # 从MinIO获取下载URL
        try:
            download_url = MINIO_CLIENT.presigned_get_object(
                MINIO_BUCKET,
                filename,
                expires=timedelta(hours=1)
            )
            print(f"[INFO] MinIO URL生成成功，长度: {len(download_url)}")
        except Exception as minio_error:
            print(f"[ERROR] MinIO错误: {minio_error}")
            raise HTTPException(status_code=500, detail=f"MinIO获取下载链接失败: {str(minio_error)}")
        
        # 调用后端安装接口（使用同步接口，因为异步接口有Bug）
        install_data = {
            "uri": download_url,
            "filename": filename,
            "force": force
        }
        print(f"[INFO] 调用后端API: {BACKEND_URL}/v1/InstallPackage")
        
        try:
            # 使用requests替代httpx解决兼容性问题
            def sync_request():
                return requests.post(
                    f"{BACKEND_URL}/v1/InstallPackage",
                    json=install_data,
                    timeout=300.0
                )
            
            # 在线程池中执行同步请求
            loop = asyncio.get_event_loop()
            with ThreadPoolExecutor() as executor:
                response = await loop.run_in_executor(executor, sync_request)
                
                print(f"[INFO] 后端响应: 状态={response.status_code}, 内容长度={len(response.text)}")
                print(f"[INFO] 响应内容前200字符: {response.text[:200]}")
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"[SUCCESS] 安装成功: {result}")
                    return result
                else:
                    error_msg = f"安装失败 (状态码{response.status_code}): {response.text}"
                    print(f"[ERROR] {error_msg}")
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"安装失败: {response.text}"
                    )
        except requests.RequestException as req_error:
            error_msg = f"无法连接到后端服务: {str(req_error)}"
            print(f"[ERROR] HTTP请求错误: {error_msg}")
            raise HTTPException(status_code=500, detail=error_msg)
                
    except HTTPException:
        raise
    except Exception as e:
        error_msg = f"安装插件失败: {str(e)}"
        print(f"[ERROR] 未知错误: {error_msg}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=error_msg)

@app.post("/api/plugins/install/batch")
async def batch_install_plugins(request: BatchInstallRequest):
    """批量安装插件"""
    try:
        plugins = request.plugins
        force = request.force
        results = []
        
        for filename in plugins:
            try:
                download_url = MINIO_CLIENT.presigned_get_object(
                    MINIO_BUCKET,
                    filename,
                    expires=timedelta(hours=1)
                )
                
                install_data = {
                    "uri": download_url,
                    "filename": filename,
                    "force": force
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
        
        return {"results": results, "total": len(plugins)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"批量安装失败: {str(e)}")

@app.get("/api/plugins/install/status/{job_id}")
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

@app.get("/api/plugins/system/status")
async def get_system_status():
    """获取系统状态"""
    try:
        # 检查后端API状态
        api_status = "offline"
        minio_status = "offline"
        
        try:
            # 使用requests替代httpx
            def sync_ping():
                return requests.get(f"{BACKEND_URL}/ping", timeout=5.0)
            
            loop = asyncio.get_event_loop()
            with ThreadPoolExecutor() as executor:
                ping_resp = await loop.run_in_executor(executor, sync_ping)
                api_status = "online" if ping_resp.status_code == 200 else "offline"
        except:
            api_status = "offline"
        
        # 检查MinIO状态
        try:
            list(MINIO_CLIENT.list_buckets())
            minio_status = "online"
        except:
            minio_status = "offline"
            
        return {
            "api_status": api_status,
            "minio_status": minio_status,
            "backend_url": BACKEND_URL,
            "minio_url": "10.10.10.224:9000",
            "minio_web": "10.10.10.224:9001",
            "timestamp": datetime.now().isoformat()
        }
            
    except Exception as e:
        return {
            "api_status": "error",
            "minio_status": "error", 
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.get("/api/plugins/installed/list")
async def get_installed_plugins():
    """获取已安装插件列表"""
    try:
        # 这里可以通过检查extensions目录或调用后端API来获取已安装插件
        return {
            "installed_plugins": [],
            "total": 0,
            "message": "已安装插件功能开发中"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("🚀 启动HiAgent插件管理前端...")
    print("📍 访问地址: http://localhost:3000")
    print("🗄️ MinIO地址: http://10.10.10.224:9001")
    print("📡 后端API: http://localhost:8000")
    
    uvicorn.run(
        "frontend_server:app",
        host="0.0.0.0",
        port=3000,
        log_level="info",
        reload=True
    )