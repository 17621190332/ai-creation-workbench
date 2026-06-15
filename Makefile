# ============================================
# AI创作工作台 - Makefile
# ============================================

.PHONY: help up down build logs migrate seed test clean restart status shell psql

# 默认目标
.DEFAULT_GOAL := help

# Docker Compose 文件
COMPOSE_FILES := -f docker-compose.yml
ifneq (,$(wildcard docker-compose.prod.yml))
	COMPOSE_FILES += -f docker-compose.prod.yml
endif

# 颜色输出
GREEN  := \033[0;32m
YELLOW := \033[1;33m
BLUE   := \033[0;34m
NC     := \033[0m

help: ## 显示帮助信息
	@echo "$(BLUE)AI创作工作台 - 可用命令$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-18s$(NC) %s\n", $$1, $$2}'
	@echo ""

up: ## 启动所有服务
	@echo "$(BLUE)启动所有服务...$(NC)"
	docker compose $(COMPOSE_FILES) up -d --remove-orphans
	@echo "$(GREEN)服务已启动。$(NC)"
	@$(MAKE) ps

down: ## 停止所有服务
	@echo "$(YELLOW)停止所有服务...$(NC)"
	docker compose $(COMPOSE_FILES) down
	@echo "$(GREEN)所有服务已停止。$(NC)"

restart: down up ## 重启所有服务

build: ## 重新构建所有镜像
	@echo "$(BLUE)构建 Docker 镜像...$(NC)"
	docker compose $(COMPOSE_FILES) build --no-cache
	@echo "$(GREEN)镜像构建完成。$(NC)"

build-up: build up ## 重新构建并启动服务

logs: ## 查看所有服务日志
	docker compose $(COMPOSE_FILES) logs -f

logs-%: ## 查看指定服务日志 (例如: make logs-api)
	docker compose $(COMPOSE_FILES) logs -f $*

migrate: ## 运行数据库迁移
	@echo "$(BLUE)运行数据库迁移...$(NC)"
	@docker compose $(COMPOSE_FILES) exec -T db psql -U postgres -d ai_creation_workbench \
		-f /docker-entrypoint-initdb.d/init_db.sql || \
		echo "$(YELLOW)数据库未运行，请先执行 make up$(NC)"

seed: ## 填充种子数据
	@echo "$(BLUE)填充种子数据...$(NC)"
	@if [ -f scripts/seed_data.py ]; then \
		python3 scripts/seed_data.py; \
		echo "$(GREEN)种子数据填充完成。$(NC)"; \
	else \
		echo "$(YELLOW)种子数据脚本不存在。$(NC)"; \
	fi

test: ## 运行测试
	@echo "$(BLUE)运行测试...$(NC)"
	docker compose $(COMPOSE_FILES) exec -T api pytest tests/ -v

test-coverage: ## 运行测试并生成覆盖率报告
	@echo "$(BLUE)运行测试 (含覆盖率)...$(NC)"
	docker compose $(COMPOSE_FILES) exec -T api pytest tests/ -v --cov=app --cov-report=html

lint: ## 代码风格检查
	@echo "$(BLUE)代码风格检查...$(NC)"
	docker compose $(COMPOSE_FILES) exec -T api ruff check .
	docker compose $(COMPOSE_FILES) exec -T api mypy app/

format: ## 代码格式化
	@echo "$(BLUE)代码格式化...$(NC)"
	docker compose $(COMPOSE_FILES) exec -T api ruff format .
	docker compose $(COMPOSE_FILES) exec -T api ruff check --fix .

clean: ## 清理所有容器、镜像和数据卷
	@echo "$(YELLOW)清理所有 Docker 资源...$(NC)"
	docker compose $(COMPOSE_FILES) down -v --rmi all --remove-orphans
	@echo "$(GREEN)清理完成。$(NC)"

clean-cache: ## 清理 Python 缓存和临时文件
	@echo "$(YELLOW)清理缓存文件...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	@echo "$(GREEN)缓存清理完成。$(NC)"

status: ps ## 查看服务状态 (别名)
ps: ## 查看服务状态
	@echo "$(BLUE)服务状态:$(NC)"
	@docker compose $(COMPOSE_FILES) ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}" 2>/dev/null || \
		echo "$(YELLOW)没有运行中的服务。$(NC)"

shell: ## 进入 API 容器 Shell
	docker compose $(COMPOSE_FILES) exec api /bin/bash

psql: ## 连接数据库
	docker compose $(COMPOSE_FILES) exec db psql -U postgres -d ai_creation_workbench

deploy: ## 完整部署流程
	@echo "$(BLUE)开始完整部署...$(NC)"
	@$(MAKE) build
	@$(MAKE) up
	@sleep 5
	@$(MAKE) migrate
	@$(MAKE) seed
	@$(MAKE) ps
	@echo "$(GREEN)部署完成！$(NC)"

env-init: ## 初始化环境配置文件
	@if [ ! -f .env ]; then \
		if [ -f .env.example ]; then \
			cp .env.example .env; \
			echo "$(GREEN)已从 .env.example 创建 .env 文件。$(NC)"; \
		else \
			echo "$(YELLOW).env.example 不存在，请手动创建 .env 文件。$(NC)"; \
		fi; \
	else \
		echo "$(YELLOW).env 文件已存在。$(NC)"; \
	fi

godot-templates: ## 列出可用的 Godot 模板
	@echo "$(BLUE)可用的 Godot 游戏模板:$(NC)"
	@find godot/templates -name "project.godot" -exec dirname {} \; | \
		sed 's|godot/templates/||' | while read line; do \
			echo "  $(GREEN)$$line$(NC)"; \
		done

comfyui-build: ## 构建 ComfyUI 镜像
	@echo "$(BLUE)构建 ComfyUI 镜像...$(NC)"
	docker build -t ai-workbench-comfyui:latest ai-services/comfyui/

comfyui-run: ## 启动 ComfyUI 服务
	@echo "$(BLUE)启动 ComfyUI 服务...$(NC)"
	docker run -d --gpus all \
		-p 8188:8188 \
		-v $$(pwd)/ai-services/comfyui/workflows:/workspace/workflows \
		-v $$(pwd)/ai-services/comfyui/output:/workspace/output \
		--name comfyui \
		ai-workbench-comfyui:latest
	@echo "$(GREEN)ComfyUI 已启动: http://localhost:8188$(NC)"

ollama-pull: ## 拉取 Ollama 模型
	@echo "$(BLUE)拉取 Ollama 模型...$(NC)"
	docker compose $(COMPOSE_FILES) exec ollama ollama pull qwen3:latest
	docker compose $(COMPOSE_FILES) exec ollama ollama pull nomic-embed-text:latest

backup-db: ## 备份数据库
	@echo "$(BLUE)备份数据库...$(NC)"
	@mkdir -p backups
	docker compose $(COMPOSE_FILES) exec -T db pg_dump -U postgres ai_creation_workbench \
		> backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)数据库备份完成。$(NC)"

restore-db: ## 恢复数据库 (用法: make restore-db FILE=backups/backup_xxx.sql)
	@echo "$(YELLOW)恢复数据库: $(FILE)$(NC)"
	docker compose $(COMPOSE_FILES) exec -T db psql -U postgres -d ai_creation_workbench < $(FILE)
	@echo "$(GREEN)数据库恢复完成。$(NC)"
