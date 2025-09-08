#!/usr/bin/env python3
"""
简化版前端服务器 - 直接调用后端API，不需要Redis
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from minio import Minio
from datetime import timedelta, datetime
import httpx
import json
import os

app = FastAPI(title="HiAgent Plugin Frontend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 配置
MINIO_CLIENT = Minio(
    "10.10.10.224:9000",
    access_key="minioadmin", 
    secret_key="minioadmin123",
    secure=False
)
BACKEND_URL = "http://localhost:8000"  # 本地后端地址
MINIO_BUCKET = "cozeplugin"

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
@app.post("/api/plugins/install") 
async def install_plugin_sync_route(request: dict):
    """完全同步安装插件 - 直接调用后端，不走MinIO"""
    try:
        print(f"[DEBUG] 同步安装请求: {request}")
        filename = request.get("filename")
        force = request.get("force", True)
        
        # 直接从MinIO获取新的下载URL
        download_url = MINIO_CLIENT.presigned_get_object(
            MINIO_BUCKET,
            filename,
            expires=timedelta(hours=1)
        )
        print(f"[DEBUG] 获取到下载URL: {download_url[:100]}...")
        
        # 直接调用后端同步安装
        install_data = {
            "uri": download_url,
            "filename": filename, 
            "force": force
        }
        
        async with httpx.AsyncClient(timeout=600.0) as client:  # 10分钟超时
            response = await client.post(
                f"{BACKEND_URL}/v1/InstallPackage",
                json=install_data
            )
            
            print(f"[DEBUG] 后端响应状态: {response.status_code}")
            print(f"[DEBUG] 后端响应内容: {response.text[:200]}...")
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "status": "success",
                    "message": f"插件 {filename} 安装成功", 
                    "data": result
                }
            else:
                return {
                    "status": "error",
                    "message": f"安装失败 ({response.status_code}): {response.text}",
                    "data": None
                }
                
    except Exception as e:
        print(f"[ERROR] 同步安装异常: {str(e)}")
        import traceback
        print(f"[ERROR] 堆栈信息: {traceback.format_exc()}")
        return {
            "status": "error", 
            "message": f"安装失败: {str(e)}",
            "data": None
        }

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
                    "etag": obj.etag,
                    "download_url": MINIO_CLIENT.presigned_get_object(
                        MINIO_BUCKET, 
                        obj.object_name, 
                        expires=timedelta(hours=1)
                    )
                }
                plugins.append(plugin_info)
        
        return {"plugins": plugins, "total": len(plugins)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取MinIO插件列表失败: {str(e)}")

@app.post("/api/plugins/install/sync")
async def install_plugin_sync(request: dict):
    """同步安装插件 - 避开Redis异步问题"""
    try:
        filename = request.get("filename")
        force = request.get("force", True)
        
        # 从MinIO获取下载URL
        download_url = MINIO_CLIENT.presigned_get_object(
            MINIO_BUCKET,
            filename,
            expires=timedelta(hours=1)
        )
        
        # 调用后端同步安装接口
        install_data = {
            "uri": download_url,
            "filename": filename,
            "force": force
        }
        
        async with httpx.AsyncClient(timeout=600.0) as client:  # 增加超时时间
            response = await client.post(
                f"{BACKEND_URL}/v1/InstallPackage",  # 使用同步安装
                json=install_data
            )
            
            if response.status_code == 200:
                return {
                    "status": "success",
                    "message": f"插件 {filename} 安装成功",
                    "data": response.json()
                }
            else:
                return {
                    "status": "error", 
                    "message": f"安装失败: {response.text}",
                    "status_code": response.status_code
                }
                
    except Exception as e:
        return {
            "status": "error",
            "message": f"安装插件失败: {str(e)}"
        }

@app.post("/api/plugins/install/async")
async def install_plugin_async(request: dict):
    """异步安装插件"""
    try:
        print(f"[DEBUG] 安装请求: {request}")
        filename = request.get("filename")
        force = request.get("force", True)
        
        print(f"[DEBUG] 尝试从MinIO获取下载URL: {filename}")
        # 从MinIO获取下载URL
        download_url = MINIO_CLIENT.presigned_get_object(
            MINIO_BUCKET,
            filename,
            expires=timedelta(hours=1)
        )
        print(f"[DEBUG] MinIO下载URL获取成功: {download_url[:100]}...")
        
        # 调用后端异步安装接口
        install_data = {
            "uri": download_url,
            "filename": filename,
            "force": force
        }
        
        async with httpx.AsyncClient(timeout=300.0) as client:
            response = await client.post(
                f"{BACKEND_URL}/v1/InstallPackage",
                json=install_data
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                # 如果异步安装失败，尝试同步安装
                try:
                    sync_response = await client.post(
                        f"{BACKEND_URL}/v1/InstallPackage",
                        json=install_data
                    )
                    if sync_response.status_code == 200:
                        return {
                            "data": {"job_id": "sync_install", "status": "completed"},
                            "message": "已转为同步安装并完成"
                        }
                except:
                    pass
                    
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"安装失败: {response.text}"
                )
                
    except Exception as e:
        print(f"[ERROR] 安装插件异常: {str(e)}")
        print(f"[ERROR] 异常类型: {type(e)}")
        import traceback
        print(f"[ERROR] 堆栈信息: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"安装插件失败: {str(e)}")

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
        api_status = "offline"
        minio_status = "offline"
        
        # 检查后端API状态
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                ping_resp = await client.get(f"{BACKEND_URL}/ping")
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
        # 通过检查extensions目录获取已安装插件
        extensions_path = "/tmp/hiagent_storage/extensions"
        installed = []
        
        if os.path.exists(extensions_path):
            for item in os.listdir(extensions_path):
                if os.path.isdir(os.path.join(extensions_path, item)):
                    installed.append({
                        "name": item,
                        "status": "installed",
                        "path": os.path.join(extensions_path, item)
                    })
        
        return {
            "installed_plugins": installed,
            "total": len(installed)
        }
    except Exception as e:
        return {
            "installed_plugins": [],
            "total": 0,
            "error": str(e)
        }

@app.get("/docs")
async def api_docs():
    """API文档重定向"""
    return {"message": "API文档", "endpoints": [
        "GET /api/plugins/minio/list - 获取MinIO插件列表",
        "POST /api/plugins/install/sync - 同步安装插件",
        "POST /api/plugins/install/async - 异步安装插件", 
        "GET /api/plugins/system/status - 系统状态",
        "GET /api/plugins/installed/list - 已安装插件"
    ]}

if __name__ == "__main__":
    import uvicorn
    print("🚀 启动HiAgent插件管理前端...")
    print("📍 访问地址: http://localhost:3000")
    print("🗄️ MinIO地址: http://10.10.10.224:9001 (Web UI)")
    print("📡 后端API: http://localhost:8000")
    print("💡 提示: 如果后端Redis未启动，将自动使用同步安装")
    
    uvicorn.run(
        "simple_frontend:app",
        host="0.0.0.0",
        port=3000,
        log_level="info",
        reload=True
    )