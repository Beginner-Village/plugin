#!/usr/bin/env python3
"""
测试MinIO连接和插件列表
"""
from minio import Minio
import requests

def test_minio_connection():
    """测试MinIO连接"""
    try:
        client = Minio(
            "10.10.10.224:9000",
            access_key="minioadmin",
            secret_key="minioadmin123", 
            secure=False
        )
        
        print("🗄️ 测试MinIO连接...")
        
        # 列出存储桶
        buckets = list(client.list_buckets())
        print(f"✅ 连接成功，找到 {len(buckets)} 个存储桶")
        
        # 检查cozeplugin存储桶
        objects = list(client.list_objects("cozeplugin"))
        whl_files = [obj for obj in objects if obj.object_name.endswith('.whl')]
        
        print(f"🔌 找到 {len(whl_files)} 个插件文件:")
        for obj in whl_files[:10]:  # 只显示前10个
            print(f"  📦 {obj.object_name} ({obj.size} bytes)")
        
        if len(whl_files) > 10:
            print(f"  ... 还有 {len(whl_files) - 10} 个插件")
            
        return True
        
    except Exception as e:
        print(f"❌ MinIO连接失败: {e}")
        return False

def test_frontend_api():
    """测试前端API"""
    try:
        print("\n🌐 测试前端API...")
        
        # 测试MinIO插件列表API
        response = requests.get("http://localhost:3000/api/plugins/minio/list", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 前端API正常，获取到 {data['total']} 个插件")
            return True
        else:
            print(f"❌ 前端API错误: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 前端API连接失败: {e}")
        return False

def test_backend_api():
    """测试后端API"""
    try:
        print("\n🔗 测试后端API...")
        
        response = requests.get("http://localhost:8000/ping", timeout=5)
        
        if response.status_code == 200:
            print("✅ 后端API正常")
            return True
        else:
            print(f"❌ 后端API错误: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 后端API连接失败: {e}")
        return False

def main():
    print("🧪 HiAgent插件管理系统连接测试\n")
    
    minio_ok = test_minio_connection()
    backend_ok = test_backend_api() 
    frontend_ok = test_frontend_api()
    
    print(f"\n📊 测试结果:")
    print(f"  MinIO存储: {'✅ 正常' if minio_ok else '❌ 异常'}")
    print(f"  后端API: {'✅ 正常' if backend_ok else '❌ 异常'}")  
    print(f"  前端API: {'✅ 正常' if frontend_ok else '❌ 异常'}")
    
    if all([minio_ok, backend_ok, frontend_ok]):
        print(f"\n🎉 所有服务正常！可以访问 http://localhost:3000 使用插件管理系统")
    else:
        print(f"\n⚠️ 部分服务异常，请检查相关配置")

if __name__ == "__main__":
    main()