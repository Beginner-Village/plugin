# CLAUDE.md - 项目更新记录

## 最新版本更新 (2025-09-08)

### 🎯 主要问题修复：前端安装功能502错误

#### 问题描述
- 前端安装按钮点击后返回502 Bad Gateway错误
- 错误详情：`{"detail":"安装失败: "}`
- 影响功能：单个插件安装功能完全不可用

#### 深度分析过程
1. **API路由问题** ✅ 已修复
   - 前端调用 `/api/plugins/install` 
   - 后端缺少对应路由，添加了路由映射

2. **端口配置混乱** ✅ 已修复
   - 统一使用8000端口 (后端实际运行端口)
   - 修正了generate_curl.py中的错误端口配置

3. **API端点不匹配** ✅ 已修复
   - 前端使用同步安装接口 `/v1/InstallPackage`
   - 异步接口 `/v1/InstallPackageAsync` 有Python解包Bug

4. **HTTP客户端兼容性问题** ✅ 关键修复
   - **根本原因**: httpx异步客户端与后端服务不兼容
   - **症状**: 所有httpx请求返回502，包括ping请求
   - **验证**: curl和requests工作正常，只有httpx失败
   - **解决方案**: 使用requests + ThreadPoolExecutor替代httpx

#### 关键修复
```python
# 原代码 (失败)
async with httpx.AsyncClient(timeout=300.0) as client:
    response = await client.post(f"{BACKEND_URL}/v1/InstallPackage", json=install_data)

# 新代码 (工作)  
def sync_request():
    return requests.post(f"{BACKEND_URL}/v1/InstallPackage", json=install_data, timeout=300.0)

loop = asyncio.get_event_loop()
with ThreadPoolExecutor() as executor:
    response = await loop.run_in_executor(executor, sync_request)
```

#### 修复的文件
- `frontend_server.py` - 主要修复HTTP客户端兼容性
- `frontend/templates/install.html` - 实现实时下载链接生成
- `frontend/static/js/api.js` - 添加获取下载链接API

#### 功能增强
1. **实时下载链接** - 解决MinIO presigned URL过期问题
2. **详细错误日志** - 便于问题诊断和调试
3. **完善的异常处理** - 区分不同类型的错误

### 🔧 技术栈配置
- **前端服务**: FastAPI + Uvicorn (端口3000)
- **后端API**: FastAPI (端口8000) 
- **MinIO**: 对象存储 (端口9000)
- **HTTP客户端**: requests + ThreadPoolExecutor (替代httpx)

### 🚀 部署说明
1. 确保后端服务运行在8000端口: `python main.py`
2. 启动前端服务: `python frontend_server.py` 
3. 访问: http://0.0.0.0:3000/install
4. MinIO管理界面: http://10.10.10.224:9001

### 🧪 测试验证
- ✅ MinIO连接和文件列表
- ✅ 前端API路由响应  
- ✅ 后端API连接和安装功能
- ✅ 实时下载链接生成
- ✅ 系统状态监控

### 📋 已知限制
- 批量安装仍使用异步接口(有Bug)，建议单个安装
- 需要确保后端服务在前端服务启动前运行
- HTTP客户端使用同步requests，可能影响高并发性能

---

## 开发命令记录

### 常用命令
```bash
# 启动后端服务
python main.py

# 启动前端服务  
python frontend_server.py

# 检查端口占用
lsof -i :8000
lsof -i :3000

# 测试API连接
curl http://localhost:8000/ping
curl http://localhost:3000/api/plugins/system/status
```

### 调试命令
```bash
# 查看运行进程
ps aux | grep python

# 测试MinIO连接
python3 -c "from minio import Minio; client = Minio('10.10.10.224:9000', 'minioadmin', 'minioadmin123', secure=False); print(list(client.list_objects('cozeplugin'))[:3])"

# 测试后端API
python3 -c "import requests; print(requests.get('http://localhost:8000/ping').text)"
```