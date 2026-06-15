# AI创作工作台 - 开发指南

## 环境要求

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose
- PostgreSQL 16+
- Redis 7+
- Godot 4.3 (用于本地测试)

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/example/ai-creation-workbench.git
cd ai-creation-workbench
```

### 2. 初始化环境

```bash
make env-init    # 创建 .env 配置文件
# 编辑 .env，填入必要的配置
```

### 3. 启动开发环境

```bash
make up          # 启动所有服务
make migrate     # 运行数据库迁移
make seed        # 填充种子数据
```

### 4. 访问服务

| 服务 | 地址 | 说明 |
|------|------|------|
| 前端 | http://localhost:3000 | Web UI |
| API 文档 | http://localhost:8000/docs | Swagger |
| ComfyUI | http://localhost:8188 | AI 图像生成 |
| Ollama | http://localhost:11434 | LLM API |
| MinIO | http://localhost:9001 | 对象存储控制台 |

### 5. 默认账号

| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | admin123 | 管理员 |
| demo_user | demo123 | 普通用户 |

## 开发工作流

### 后端开发

```bash
# 进入 API 容器
make shell

# 运行测试
make test

# 代码检查
make lint

# 代码格式化
make format
```

### 前端开发

```bash
cd frontend
npm install
npm run dev
```

### 数据库操作

```bash
# 连接数据库
make psql

# 备份数据库
make backup-db

# 恢复数据库
make restore-db FILE=backups/backup_xxx.sql
```

## Godot 模板

### 可用模板

```bash
make godot-templates    # 列出所有模板
```

| 模板路径 | 类型 | 说明 |
|---------|------|------|
| 2d/platformer | 2D | 平台跳跃游戏 |
| 2d/topdown | 2D | 俯视视角游戏 |
| 3d/fps | 3D | 第一人称射击 |

### 模板中的 AI 注入点

Godot 模板脚本中包含 `{{AI_*}}` 标记，AI 可以自动填充这些区域：

- `{{AI_INIT_CODE}}` - 初始化代码
- `{{AI_PHYSICS_CODE}}` - 物理处理代码
- `{{AI_CUSTOM_METHODS}}` - 自定义方法
- `{{AI_PATROL_CODE}}` - 巡逻行为 (敌人)
- `{{AI_CHASE_CODE}}` - 追逐行为 (敌人)
- `{{AI_ATTACK_CODE}}` - 攻击行为 (敌人)

## AI 服务

### Ollama (LLM)

```bash
# 拉取模型
make ollama-pull

# 创建自定义模型
cd ai-services/ollama
ollama create ai-game-assistant -f Modelfile

# 测试
ollama run ai-game-assistant
```

### ComfyUI (图像生成)

```bash
# 构建镜像
make comfyui-build

# 启动服务
make comfyui-run
```

工作流文件位于 `ai-services/comfyui/workflows/`：
- `image_generation.json` - 文生图
- `sprite_generation.json` - 精灵表生成
- `texture_generation.json` - 纹理生成

## 常用命令

```bash
make help          # 显示所有命令
make up            # 启动服务
make down          # 停止服务
make restart       # 重启服务
make build         # 重新构建
make logs          # 查看日志
make ps            # 服务状态
make deploy        # 完整部署
make clean         # 清理所有
```

## 项目结构

```
ai-creation-workbench/
├── frontend/           # React 前端应用
│   ├── src/
│   │   ├── components/ # 组件
│   │   ├── pages/      # 页面
│   │   ├── hooks/      # 自定义 Hooks
│   │   ├── services/   # API 服务
│   │   └── stores/     # 状态管理
│   └── public/
├── backend/            # FastAPI 后端
│   ├── app/
│   │   ├── api/v1/     # API v1 路由
│   │   ├── core/       # 核心配置
│   │   ├── models/     # SQLAlchemy 模型
│   │   ├── schemas/    # Pydantic 模式
│   │   ├── services/   # 业务逻辑
│   │   └── utils/      # 工具函数
│   ├── alembic/        # 数据库迁移
│   └── tests/
├── ai-services/        # AI 服务配置
│   ├── comfyui/
│   │   ├── workflows/  # ComfyUI 工作流
│   │   └── Dockerfile
│   └── ollama/
│       └── Modelfile
├── godot/              # Godot 模板
│   └── templates/
│       ├── 2d/
│       │   ├── platformer/
│       │   └── topdown/
│       └── 3d/
│           └── fps/
├── scripts/            # 脚本
│   ├── init_db.sql     # 数据库初始化
│   ├── seed_data.py    # 种子数据
│   └── deploy.sh       # 部署脚本
├── docs/               # 文档
├── docker-compose.yml
├── Makefile
└── .gitignore
```

## API 概览

### 认证
- `POST /api/v1/auth/login` - 登录
- `POST /api/v1/auth/register` - 注册
- `POST /api/v1/auth/refresh` - 刷新 Token

### 项目
- `GET /api/v1/projects` - 项目列表
- `POST /api/v1/projects` - 创建项目
- `GET /api/v1/projects/{id}` - 项目详情
- `PUT /api/v1/projects/{id}` - 更新项目
- `DELETE /api/v1/projects/{id}` - 删除项目

### AI
- `POST /api/v1/ai/chat` - 发送对话消息
- `WS /api/v1/ai/chat/stream` - 流式对话
- `POST /api/v1/ai/generate` - 创建生成任务
- `GET /api/v1/ai/tasks/{id}` - 任务状态

### 构建
- `POST /api/v1/builds` - 创建构建任务
- `GET /api/v1/builds/{id}` - 构建状态
- `GET /api/v1/builds/{id}/download` - 下载产物

## 常见问题

### 数据库连接失败
检查 `docker-compose.yml` 中的数据库配置，确保 `.env` 中的连接信息正确。

### ComfyUI GPU 不可用
确保安装了 NVIDIA 驱动和 nvidia-container-toolkit：
```bash
nvidia-smi
docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi
```

### Godot 模板无法打开
模板文件兼容 Godot 4.3+，使用旧版本可能无法识别。请在 Godot 编辑器中导入项目文件夹。
