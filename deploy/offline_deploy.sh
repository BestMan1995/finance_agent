#!/bin/bash

# 财务智能Agent系统离线部署脚本
# 用于在没有互联网连接的环境中部署系统

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查必要的命令
check_requirements() {
    log_info "检查系统要求..."
    
    commands=("docker" "docker-compose" "tar" "gzip")
    for cmd in "${commands[@]}"; do
        if ! command -v $cmd &> /dev/null; then
            log_error "$cmd 命令未找到，请先安装"
            exit 1
        fi
    done
    
    log_info "系统要求检查完成"
}

# 创建目录结构
create_directories() {
    log_info "创建目录结构..."
    
    directories=(
        "data/uploads"
        "data/exports" 
        "data/temp"
        "logs"
        "models/ocr"
        "models/embedding"
        "backup"
        "ssl"
    )
    
    for dir in "${directories[@]}"; do
        mkdir -p "$dir"
        log_info "创建目录: $dir"
    done
    
    log_info "目录结构创建完成"
}

# 解压依赖包
extract_dependencies() {
    log_info "解压Python依赖包..."
    
    if [ -f "dependencies/python_packages.tar.gz" ]; then
        tar -xzf dependencies/python_packages.tar.gz -C /tmp/
        pip install --no-index --find-links=/tmp/python_packages -r requirements.txt
        log_info "Python依赖包安装完成"
    else
        log_warn "未找到Python依赖包，尝试在线安装..."
        pip install -r requirements.txt
    fi
}

# 导入Docker镜像
import_docker_images() {
    log_info "导入Docker镜像..."
    
    if [ -f "docker_images.tar.gz" ]; then
        tar -xzf docker_images.tar.gz
        for image in docker_images/*.tar; do
            docker load -i "$image"
            log_info "导入镜像: $image"
        done
        rm -rf docker_images
        log_info "Docker镜像导入完成"
    else
        log_warn "未找到Docker镜像文件，将在线拉取..."
    fi
}

# 初始化数据库
init_database() {
    log_info "初始化数据库..."
    
    # 检查MySQL容器是否运行
    if ! docker ps | grep finance_mysql &> /dev/null; then
        log_info "启动MySQL容器..."
        docker-compose up -d mysql
        sleep 30
    fi
    
    # 执行初始化脚本
    if [ -f "init_db.sql" ]; then
        docker exec -i finance_mysql mysql -u root -p"${DB_PASSWORD}" < init_db.sql
        log_info "数据库初始化完成"
    else
        log_warn "未找到数据库初始化脚本"
    fi
}

# 配置环境变量
setup_environment() {
    log_info "配置环境变量..."
    
    if [ ! -f ".env" ]; then
        if [ -f ".env.example" ]; then
            cp .env.example .env
            log_info "已复制.env.example到.env，请根据实际情况修改配置"
        else
            log_warn "未找到.env.example文件"
        fi
    else
        log_info ".env文件已存在"
    fi
}

# 设置权限
set_permissions() {
    log_info "设置文件权限..."
    
    chmod +x deploy/*.sh
    chmod -R 755 data/
    chmod -R 755 logs/
    chmod -R 755 models/
    
    log_info "权限设置完成"
}

# 启动服务
start_services() {
    log_info "启动所有服务..."
    
    docker-compose up -d
    
    log_info "等待服务启动..."
    sleep 60
    
    # 检查服务状态
    if docker-compose ps | grep -q "Up"; then
        log_info "服务启动成功"
        docker-compose ps
    else
        log_error "部分服务启动失败"
        docker-compose ps
        exit 1
    fi
}

# 健康检查
health_check() {
    log_info "执行健康检查..."
    
    # 检查主应用
    if curl -f http://localhost:8501/_stcore/health &> /dev/null; then
        log_info "主应用健康检查通过"
    else
        log_warn "主应用健康检查失败"
    fi
    
    # 检查数据库连接
    if docker exec finance_mysql mysql -u root -p"${DB_PASSWORD}" -e "SELECT 1" &> /dev/null; then
        log_info "数据库连接检查通过"
    else
        log_warn "数据库连接检查失败"
    fi
    
    # 检查Redis连接
    if docker exec finance_redis redis-cli ping &> /dev/null; then
        log_info "Redis连接检查通过"
    else
        log_warn "Redis连接检查失败"
    fi
}

# 显示部署信息
show_deployment_info() {
    log_info "部署完成！"
    echo ""
    echo "==================================="
    echo "财务智能Agent系统部署信息"
    echo "==================================="
    echo "主应用地址: http://localhost:8501"
    echo "数据库端口: 3306"
    echo "Redis端口: 6379"
    echo "Chroma端口: 8000"
    echo ""
    echo "常用命令:"
    echo "查看日志: docker-compose logs -f"
    echo "重启服务: docker-compose restart"
    echo "停止服务: docker-compose down"
    echo "查看状态: docker-compose ps"
    echo "==================================="
}

# 主函数
main() {
    log_info "开始财务智能Agent系统离线部署..."
    
    check_requirements
    create_directories
    extract_dependencies
    import_docker_images
    setup_environment
    set_permissions
    init_database
    start_services
    health_check
    show_deployment_info
    
    log_info "离线部署完成！"
}

# 错误处理
trap 'log_error "部署过程中发生错误，请检查日志"; exit 1' ERR

# 执行主函数
main "$@"
