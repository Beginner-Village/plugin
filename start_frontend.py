#!/usr/bin/env python3
"""
HiAgent插件管理前端启动脚本
"""
import sys
import os
import subprocess
from pathlib import Path

def main():
    # 确保在正确的目录
    project_root = Path(__file__).parent
    frontend_dir = project_root / "frontend"
    
    if not frontend_dir.exists():
        print("❌ frontend目录不存在，请检查项目结构")
        return 1
    
    os.chdir(frontend_dir)
    
    print("🚀 启动HiAgent插件管理前端...")
    print("📍 前端地址: http://localhost:3000")
    print("📍 后端地址: http://localhost:8000")
    print("🗄️ MinIO地址: http://10.10.10.224:9000")
    print()
    
    try:
        # 使用uv运行前端服务器
        subprocess.run([
            "uv", "run", "python", "app/main.py"
        ], check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 启动失败: {e}")
        return 1
    except KeyboardInterrupt:
        print("\n👋 前端服务已停止")
        return 0

if __name__ == "__main__":
    exit(main())