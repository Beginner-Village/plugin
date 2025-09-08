from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os

from app.routers import plugins, static

app = FastAPI(
    title="HiAgent Plugin Frontend",
    description="HiAgent插件管理前端系统",
    version="0.1.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")

# 模板引擎
templates = Jinja2Templates(directory="frontend/templates")

# 包含路由
app.include_router(plugins.router)
app.include_router(static.router)

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "ok",
        "service": "hiagent-frontend",
        "version": "0.1.0"
    }

if __name__ == "__main__":
    # 检查是否为生产环境
    is_prod = os.getenv("ENV") == "production"
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=3000,
        reload=not is_prod,
        log_level="info"
    )