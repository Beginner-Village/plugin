#!/usr/bin/env python3
"""
简化的前端启动脚本
"""
import sys
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir.parent))

try:
    from app.main import app
    print("✅ 前端应用加载成功")
except ImportError as e:
    print(f"❌ 导入错误: {e}")
    print("尝试创建基础应用...")
    
    from fastapi import FastAPI, Request
    from fastapi.responses import HTMLResponse, FileResponse
    from fastapi.middleware.cors import CORSMiddleware
    import os
    
    app = FastAPI(title="HiAgent Frontend", version="0.1.0")
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    @app.get("/")
    async def read_root():
        file_path = "templates/index.html"
        if os.path.exists(file_path):
            return FileResponse(file_path, media_type="text/html")
        return {"message": "HiAgent Frontend Running", "status": "ok"}
    
    @app.get("/static/{file_path:path}")
    async def static_files(file_path: str):
        file_location = f"static/{file_path}"
        if os.path.exists(file_location):
            return FileResponse(file_location)
        return {"error": "File not found"}
    
    print("✅ 基础应用创建成功")

if __name__ == "__main__":
    import uvicorn
    print("🚀 启动HiAgent插件管理前端...")
    print("📍 访问地址: http://localhost:3000")
    print("📚 API文档: http://localhost:3000/docs")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=3000,
        log_level="info",
        reload=True
    )