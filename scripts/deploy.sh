#!/bin/bash
# ============================================
# AI创作工作台 - 部署脚本
# ============================================
set -euo pipefail

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置
PROJECT_DIR="/workspace/ai-creation-workbench"
GIT_REPO="${GIT_REPO:-https://github.com/example/ai-creation-workbench.git}"
GIT_BRANCH="${GIT_BRANCH:-main}"
DOCKER_COMPOSE_FILE="docker-compose.yml"
DOCKER_COMPOSE_PROD_FILE="docker-compose.prod.yml"
ENV_FILE=".env"

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# ============================================
# 1. 环境检查
# ============================================
check_prerequisites() {
    log_info "检查前置依赖..."

    local missing=()

    command -v git &>/dev/null || missing+=("git")
    command -v docker &>/dev/null || missing+=("docker")
    command -v docker compose &>/dev/null || missing+=("docker compose")

    if [[ ${#missing[@]} -gt 0 ]]; then
        log_error "缺少以下依赖: ${missing[*]}"
        log_error "请先安装缺少的依赖后重试。"
        exit 1
    fi

    # 检查 Docker 是否运行
    if ! docker info &>/dev/null; then
        log_error "Docker 未运行，请先启动 Docker 服务。"
        exit 1
    fi

    log_success "所有前置依赖检查通过。"
}

# ============================================
# 2. 拉取代码
# ============================================
pull_code() {
    log_info "拉取代码..."

    if [[ -d "$PROJECT_DIR/.git" ]]; then
        log_info "项目已存在，执行 git pull..."
        cd "$PROJECT_DIR"
        git fetch origin
        git checkout "$GIT_BRANCH"
        git pull origin "$GIT_BRANCH"
    else
        log_info "克隆项目..."
        git clone --branch "$GIT_BRANCH" "$GIT_REPO" "$PROJECT_DIR"
        cd "$PROJECT_DIR"
    fi

    log_success "代码拉取完成。"
}

# ============================================
# 3. 环境变量配置
# ============================================
setup_env() {
    log_info "配置环境变量..."

    if [[ ! -f "$PROJECT_DIR/$ENV_FILE" ]]; then
        if [[ -f "$PROJECT_DIR/.env.example" ]]; then
            cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/$ENV_FILE"
            log_warn "已从 .env.example 创建 .env 文件，请根据实际环境修改配置。"
        else
            log_warn ".env 文件不存在，将使用默认配置。"
        fi
    fi

    # 生成随机密钥（如需要）
    if ! grep -q "SECRET_KEY" "$PROJECT_DIR/$ENV_FILE" 2>/dev/null; then
        echo "SECRET_KEY=$(openssl rand -hex 32)" >> "$PROJECT_DIR/$ENV_FILE"
        log_info "已生成随机 SECRET_KEY。"
    fi
}

# ============================================
# 4. 构建 Docker 镜像
# ============================================
build_images() {
    log_info "构建 Docker 镜像..."

    cd "$PROJECT_DIR"

    local compose_files=("-f" "$DOCKER_COMPOSE_FILE")
    if [[ -f "$DOCKER_COMPOSE_PROD_FILE" ]]; then
        compose_files+=("-f" "$DOCKER_COMPOSE_PROD_FILE")
    fi

    docker compose "${compose_files[@]}" build --no-cache --pull

    log_success "Docker 镜像构建完成。"
}

# ============================================
# 5. 数据库迁移
# ============================================
run_migrations() {
    log_info "运行数据库迁移..."

    cd "$PROJECT_DIR"

    # 等待数据库就绪
    log_info "等待数据库服务就绪..."
    local max_attempts=30
    local attempt=0

    while [[ $attempt -lt $max_attempts ]]; do
        if docker compose exec -T db pg_isready -U postgres &>/dev/null; then
            log_success "数据库已就绪。"
            break
        fi
        attempt=$((attempt + 1))
        sleep 2
    done

    if [[ $attempt -ge $max_attempts ]]; then
        log_error "数据库启动超时。"
        exit 1
    fi

    # 执行迁移
    if [[ -f "$PROJECT_DIR/scripts/init_db.sql" ]]; then
        log_info "执行数据库初始化..."
        docker compose exec -T db psql -U postgres -d ai_creation_workbench \
            -f /docker-entrypoint-initdb.d/init_db.sql
    fi

    log_success "数据库迁移完成。"
}

# ============================================
# 6. 启动服务
# ============================================
start_services() {
    log_info "启动所有服务..."

    cd "$PROJECT_DIR"

    local compose_files=("-f" "$DOCKER_COMPOSE_FILE")
    if [[ -f "$DOCKER_COMPOSE_PROD_FILE" ]]; then
        compose_files+=("-f" "$DOCKER_COMPOSE_PROD_FILE")
    fi

    docker compose "${compose_files[@]}" up -d --remove-orphans

    log_success "服务已启动。"
}

# ============================================
# 7. 健康检查
# ============================================
health_check() {
    log_info "执行健康检查..."

    cd "$PROJECT_DIR"

    local services
    services=$(docker compose ps --services 2>/dev/null || true)

    if [[ -z "$services" ]]; then
        log_warn "未检测到运行中的服务。"
        return
    fi

    local all_healthy=true
    local max_wait=60
    local waited=0

    while [[ $waited -lt $max_wait ]]; do
        all_healthy=true

        for service in $services; do
            local status
            status=$(docker compose ps --format json "$service" 2>/dev/null | \
                python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('Health',''))" 2>/dev/null || echo "")

            if [[ "$status" == "healthy" ]]; then
                log_success "$service: healthy"
            elif [[ "$status" == "starting" ]]; then
                log_info "$service: starting..."
                all_healthy=false
            else
                log_warn "$service: $status"
            fi
        done

        if $all_healthy; then
            break
        fi

        sleep 5
        waited=$((waited + 5))
    done

    if $all_healthy; then
        log_success "所有服务健康检查通过！"
    else
        log_warn "部分服务可能尚未完全就绪，请稍后重试。"
    fi

    # 打印服务列表
    echo ""
    log_info "当前运行的服务:"
    docker compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"
}

# ============================================
# 8. 填充种子数据（可选）
# ============================================
seed_data() {
    log_info "填充种子数据..."

    cd "$PROJECT_DIR"

    if [[ -f "$PROJECT_DIR/scripts/seed_data.py" ]]; then
        python3 "$PROJECT_DIR/scripts/seed_data.py"
    fi

    log_success "种子数据填充完成。"
}

# ============================================
# 主流程
# ============================================
main() {
    echo ""
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}  AI创作工作台 - 部署脚本${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""

    local mode="${1:-full}"

    case "$mode" in
        check)
            check_prerequisites
            ;;
        pull)
            check_prerequisites
            pull_code
            ;;
        build)
            check_prerequisites
            build_images
            ;;
        migrate)
            run_migrations
            ;;
        start)
            start_services
            health_check
            ;;
        seed)
            seed_data
            ;;
        health)
            health_check
            ;;
        full|deploy)
            check_prerequisites
            pull_code
            setup_env
            build_images
            start_services
            run_migrations
            seed_data
            health_check
            ;;
        *)
            echo "用法: $0 {check|pull|build|migrate|start|seed|health|full|deploy}"
            echo ""
            echo "  check   - 检查前置依赖"
            echo "  pull    - 拉取最新代码"
            echo "  build   - 构建 Docker 镜像"
            echo "  migrate - 运行数据库迁移"
            echo "  start   - 启动服务"
            echo "  seed    - 填充种子数据"
            echo "  health  - 健康检查"
            echo "  full    - 完整部署流程"
            exit 1
            ;;
    esac

    echo ""
    log_success "操作完成！"
}

main "$@"
