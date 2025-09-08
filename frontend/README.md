# HiAgent 插件管理前端系统

基于后端API的现代化插件管理前端界面，采用科技感设计风格。

## 项目概述

### 功能特性
- 🔌 **插件管理**: 查看、安装、删除插件
- 📊 **实时监控**: 系统状态、任务进度跟踪
- 🎨 **科技感UI**: 现代化界面设计，支持深色主题
- ⚡ **高性能**: 本地Tailwind CSS，快速页面加载
- 📱 **响应式设计**: 适配各种屏幕尺寸

### 技术栈
- **前端**: HTML5 + Tailwind CSS + Vanilla JavaScript
- **后端**: FastAPI + Python
- **构建工具**: uv
- **CSS框架**: Tailwind CSS (本地化)

## 项目结构

```
frontend/
├── app/
│   ├── main.py              # FastAPI应用入口
│   ├── routers/             # 路由模块
│   │   ├── __init__.py
│   │   ├── plugins.py       # 插件相关路由
│   │   └── static.py        # 静态文件路由
│   ├── models/              # 数据库模型
│   │   ├── __init__.py
│   │   └── plugin.py        # 插件模型
│   └── schemas/             # Pydantic验证模型
│       ├── __init__.py
│       └── plugin.py        # 插件Schema
├── static/                  # 静态资源
│   ├── css/
│   │   └── tailwind.min.css # 本地Tailwind CSS
│   ├── js/
│   │   ├── api.js           # API客户端
│   │   ├── components.js    # 可复用组件
│   │   └── utils.js         # 工具函数
│   └── assets/              # 图片、图标等
├── templates/               # HTML模板
│   ├── index.html           # 主入口页面
│   ├── plugins.html         # 插件列表页面
│   ├── plugin-detail.html   # 插件详情页面
│   ├── install.html         # 插件安装页面
│   └── monitor.html         # 系统监控页面
├── pyproject.toml           # uv项目配置
└── README.md                # 项目文档
```

## 界面设计规划

### 1. 主入口页面 (index.html)
- **导航栏**: 科技感菜单，包含所有功能入口
- **Dashboard**: 系统概览、插件统计
- **Tab组织**: 插件管理、系统监控、设置
- **状态指示器**: 实时显示系统健康状态

### 2. 插件列表页面 (plugins.html)
- **插件卡片**: 展示插件名称、版本、状态、图标
- **筛选功能**: 按分类、状态筛选插件
- **操作按钮**: 安装、删除、查看详情
- **搜索框**: 快速查找插件

### 3. 插件详情页面 (plugin-detail.html)
- **插件信息**: 详细元数据展示
- **工具列表**: 插件包含的工具及其描述
- **配置面板**: 插件配置项设置
- **执行区域**: 在线测试插件工具

### 4. 插件安装页面 (install.html)
- **安装方式**: 支持URL、本地文件上传
- **进度跟踪**: 异步安装进度实时显示
- **安装日志**: 详细安装过程日志
- **错误处理**: 安装失败时的重试机制

### 5. 系统监控页面 (monitor.html)
- **系统状态**: API连通性、服务健康状态
- **任务队列**: 异步任务状态监控
- **日志管理**: 实时日志查看、级别设置
- **性能指标**: 系统资源使用情况

## API接口映射

### 核心API端点
- `GET /ping` → 系统健康检查
- `POST /v1/GetPackageMetadata` → 获取插件元数据
- `POST /v1/InstallPackage` → 同步安装插件
- `POST /v1/InstallPackageAsync` → 异步安装插件
- `POST /v1/DeletePackage` → 删除插件
- `POST /v1/RunPluginTool` → 执行插件工具
- `POST /v1/GetPluginIcon` → 获取插件图标

### 前端API封装
```javascript
class PluginAPI {
  static baseURL = 'http://localhost:8000'
  
  // 系统状态
  static async ping()
  static async setLogLevel(level, logger)
  
  // 插件管理
  static async getPluginMetadata(pkg, version)
  static async installPlugin(uri, filename, force)
  static async deletePlugin(pkg, version)
  static async getPluginIcon(pkg, version, plugin)
  
  // 插件执行
  static async runPluginTool(pkg, version, plugin, tool, input, cfg)
  static async validatePlugin(pkg, version, plugin, cfg)
  
  // 异步任务
  static async installPluginAsync(uri, filename, force)
  static async getAsyncStatus(jobId)
  static async retryInstall(jobId)
  static async cancelInstall(jobId)
}
```

## 科技感设计元素

### 视觉风格
- **配色方案**: 深色主题，蓝色/紫色渐变
- **动画效果**: 平滑过渡、悬停动画
- **字体**: Mono字体用于代码区域
- **图标**: 现代化扁平图标

### UI组件
- **卡片设计**: 玻璃形态效果，边框发光
- **按钮样式**: 渐变背景，悬停发光效果
- **表格**: 斑马纹，悬停高亮
- **状态指示**: LED风格指示灯
- **进度条**: 发光效果进度条

### 交互体验
- **响应式布局**: 适配桌面、平板、手机
- **实时更新**: WebSocket或轮询更新状态
- **错误提示**: 优雅的错误信息展示
- **加载状态**: 科技感loading动画

## 开发计划

### Phase 1: 基础架构 (1-2天)
1. 搭建项目结构
2. 配置Tailwind CSS本地文件
3. 创建FastAPI前端服务器
4. 开发API客户端封装

### Phase 2: 核心界面 (2-3天)
1. 开发主入口页面
2. 实现插件列表页面
3. 创建插件详情页面
4. 设计科技感UI组件

### Phase 3: 高级功能 (2-3天)
1. 插件安装页面
2. 系统监控页面
3. 实时状态更新
4. 错误处理优化

### Phase 4: 优化完善 (1天)
1. 性能优化
2. 界面细节调整
3. 测试用例覆盖
4. 文档完善

## 启动方式

### 开发环境
```bash
# 安装依赖
uv sync

# 启动前端服务器
uv run python app/main.py

# 访问地址
# http://localhost:3000 - 前端界面
# http://localhost:3000/docs - API文档
```

### 生产环境
```bash
# 构建优化版本
uv run python -m app.main --prod

# 使用Docker部署
docker build -t hiagent-frontend .
docker run -p 3000:3000 hiagent-frontend
```

## 技术细节

### Tailwind CSS配置
- 下载最新版本到 `static/css/tailwind.min.css`
- 自定义科技感配色主题
- 响应式断点配置

### JavaScript架构
- 模块化API客户端
- 可复用UI组件
- 状态管理（简单状态机）
- 事件驱动更新

### FastAPI服务器
- 静态文件服务
- 代理后端API
- 跨域处理
- 开发热重载

## 安全考虑

- **输入验证**: 前端表单验证
- **错误处理**: 优雅的错误提示
- **授权检查**: API调用权限验证
- **数据清理**: 防止XSS攻击

## 浏览器兼容性

- **现代浏览器**: Chrome 90+, Firefox 88+, Safari 14+
- **移动端**: iOS Safari 14+, Chrome Mobile 90+
- **优雅降级**: 旧浏览器基础功能支持

## 贡献指南

1. Fork项目仓库
2. 创建功能分支
3. 提交代码变更
4. 创建Pull Request
5. 代码审查通过后合并

---

*本项目基于MIT许可证开源，欢迎贡献代码和反馈建议。*