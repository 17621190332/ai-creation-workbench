# 🎮 AI创作工作台 (AI Creation Workbench)

> 超大型AI创作工作台 — 一站式AI驱动的游戏与数字内容创作平台

## 项目概述

AI创作工作台是一个集成了AI生成能力的全栈创作平台。MVP阶段聚焦AI游戏生成，支持通过文本描述生成2D/2.5D/3D游戏，并提供实时参数调整、资产生成、可视化编辑等能力。

### 核心特性
- 🤖 **AI游戏生成**：文本描述生成可玩游戏（2D/2.5D/3D）
- 🎨 **AI资产创作**：角色、场景、道具等游戏资产AI生成
- 🔧 **可视化编辑器**：Web端场景编辑、属性调整、脚本编辑
- 👁️ **实时预览**：WebAssembly嵌入Godot游戏引擎，实时预览
- ⚡ **实时参数调整**：游戏中参数实时修改，所见即所得
- 🚀 **一键导出**：Web/桌面/移动端多平台导出

### 技术栈

| 层级 | 技术 |
|------|------|
| **前端** | Next.js 15 + React 19 + TypeScript + Tailwind CSS + Shadcn/ui |
| **后端** | Python 3.12 + FastAPI + Celery + Redis + PostgreSQL |
| **游戏引擎** | Godot 4.4 (MIT开源，2D/2.5D/3D) |
| **AI模型** | Ollama (文本/代码) + ComfyUI (图片/视频) + MusicGen (音频) |
| **存储** | MinIO (S3兼容对象存储) |
| **部署** | Docker Compose |

### 设计理念

对标 IDEO、IBM、微软、谷歌、苹果、字节跳动、阿里巴巴、腾讯、华为、Clay 等顶级公司的产品设计方法论：
- **以人为本**：IDEO设计思维，关注创作者真实需求
- **极简高效**：IBM企业设计思维，降低认知负担
- **技术驱动**：微软/谷歌的AI优先策略
- **体验至上**：苹果的细节打磨
- **数据智能**：字节/阿里/腾讯的数据驱动运营

## 快速开始

### 环境要求
- Docker & Docker Compose
- Node.js 22+
- Python 3.12+
- NVIDIA GPU (可选，用于AI加速)

### 一键启动

```bash
# 1. 克隆项目
git clone <repo-url>
cd ai-creation-workbench

# 2. 初始化环境
make env-init

# 3. 启动所有服务
make up

# 4. 拉取AI模型（可选）
make ollama-pull

# 5. 访问
# 前端: http://localhost:3000
# API文档: http://localhost:8000/docs
# MinIO控制台: http://localhost:9001
```

### 常用命令

```bash
make help          # 显示所有命令
make up            # 启动所有服务
make down          # 停止所有服务
make build         # 重新构建镜像
make logs          # 查看日志
make migrate       # 数据库迁移
make seed          # 填充种子数据
make test          # 运行测试
make deploy        # 完整部署流程
make backup-db     # 备份数据库
```

## 项目结构

```
ai-creation-workbench/
├── frontend/          # Next.js 15 前端
│   ├── app/           # App Router 页面
│   ├── components/    # 组件
│   ├── stores/        # Zustand 状态管理
│   ├── lib/           # 工具库
│   └── types/         # TypeScript 类型
├── backend/           # FastAPI 后端
│   ├── app/
│   │   ├── api/       # API 路由
│   │   ├── models/    # 数据库模型
│   │   ├── schemas/   # Pydantic Schema
│   │   ├── services/  # 业务逻辑
│   │   ├── integrations/ # AI/Godot 集成
│   │   └── tasks/     # Celery 异步任务
│   └── tests/         # 测试
├── godot/             # Godot 引擎相关
│   └── templates/     # 游戏模板 (2D/2.5D/3D)
├── ai-services/       # AI 服务配置
│   ├── ollama/
│   └── comfyui/
├── scripts/           # 运维脚本
└── docs/              # 文档
```

## API 概览

| 模块 | 端点 | 说明 |
|------|------|------|
| 认证 | `/api/v1/auth/*` | 注册、登录、Token刷新 |
| 项目 | `/api/v1/projects/*` | 项目CRUD |
| 游戏 | `/api/v1/projects/{id}/scenes/*` | 场景管理、构建 |
| 资产 | `/api/v1/assets/*` | 资产上传、管理 |
| AI | `/api/v1/ai/*` | AI对话、生成 |
| WebSocket | `/ws/projects/{id}/*` | 编辑器同步、预览通信 |

## 开发路线图

- [x] Phase 1: 基础架构搭建
- [x] Phase 2: AI服务集成
- [x] Phase 3: Godot引擎集成
- [x] Phase 4: 前端工作台
- [ ] Phase 5: 全链路打通与优化
- [ ] Phase 6: 多模态扩展 (音乐/视频/小说)
- [ ] Phase 7: 协作功能
- [ ] Phase 8: 市场与发布

## 许可证

MIT License
