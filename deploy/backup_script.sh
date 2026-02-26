#!/bin/bash

# 财务智能Agent系统数据备份脚本
# 用于备份重要数据和配置

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 配置变量
BACKUP_DIR="./backup"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_NAME="finance_agent_backup_${TIMESTAMP}"
TEMP_BACKUP_DIR="${BACKUP_DIR}/${BACKUP_NAME}"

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

# 创建备份目录
create_backup_dir() {
    log_info "创建备份目录: ${TEMP_BACKUP_DIR}"
    mkdir -p "${TEMP_BACKUP_DIR}"
    mkdir -p "${TEMP_BACKUP_DIR}/database"
    mkdir -p "${TEMP_BACKUP_DIR}/data"
    mkdir -p "${TEMP_BACKUP_DIR}/config"
    mkdir -p "${TEMP_BACKUP_DIR}/logs"
    mkdir -p "${TEMP_BACKUP_DIR}/models"
}

# 备份数据库
backup_database() {
    log_info "备份数据库..."
    
    # 检查MySQL容器是否运行
    if docker ps | grep finance_mysql &> /dev/null; then
        # 备份所有数据库
        docker exec finance_mysql mysqldump -u root -p"${DB_PASSWORD}" --all-databases > "${TEMP_BACKUP_DIR}/database/all_databases.sql"
        
        # 备份特定数据库
        docker exec finance_mysql mysqldump -u root -p"${DB_PASSWORD}" finance_agent > "${TEMP_BACKUP_DIR}/database/finance_agent.sql"
        
        # 备份数据库结构
        docker exec finance_mysql mysqldump -u root -p"${DB_PASSWORD}" --no-data finance_agent > "${TEMP_BACKUP_DIR}/database/schema.sql"
        
        log_info "数据库备份完成"
    else
        log_warn "MySQL容器未运行，跳过数据库备份"
    fi
}

# 备份数据文件
backup_data_files() {
    log_info "备份数据文件..."
    
    if [ -d "./data" ]; then
        cp -r ./data "${TEMP_BACKUP_DIR}/"
        log_info "数据文件备份完成"
    else
        log_warn "数据目录不存在，跳过数据文件备份"
    fi
}

# 备份配置文件
backup_config() {
    log_info "备份配置文件..."
    
    # 备份环境配置
    if [ -f ".env" ]; then
        cp .env "${TEMP_BACKUP_DIR}/config/"
    fi
    
    if [ -f ".env.example" ]; then
        cp .env.example "${TEMP_BACKUP_DIR}/config/"
    fi
    
    # 备份Docker配置
    if [ -f "docker-compose.yml" ]; then
        cp docker-compose.yml "${TEMP_BACKUP_DIR}/config/"
    fi
    
    if [ -f "Dockerfile" ]; then
        cp Dockerfile "${TEMP_BACKUP_DIR}/config/"
    fi
    
    # 备份配置模块
    if [ -d "./config" ]; then
        cp -r ./config "${TEMP_BACKUP_DIR}/"
    fi
    
    log_info "配置文件备份完成"
}

# 备份日志文件
backup_logs() {
    log_info "备份日志文件..."
    
    if [ -d "./logs" ]; then
        cp -r ./logs "${TEMP_BACKUP_DIR}/"
        log_info "日志文件备份完成"
    else
        log_warn "日志目录不存在，跳过日志文件备份"
    fi
}

# 备份模型文件
backup_models() {
    log_info "备份模型文件..."
    
    if [ -d "./models" ]; then
        cp -r ./models "${TEMP_BACKUP_DIR}/"
        log_info "模型文件备份完成"
    else
        log_warn "模型目录不存在，跳过模型文件备份"
    fi
}

# 备份知识库
backup_knowledge_base() {
    log_info "备份知识库..."
    
    if [ -d "./knowledge_base/data" ]; then
        cp -r ./knowledge_base/data "${TEMP_BACKUP_DIR}/knowledge_data"
        log_info "知识库备份完成"
    else
        log_warn "知识库数据目录不存在，跳过知识库备份"
    fi
}

# 生成备份信息文件
generate_backup_info() {
    log_info "生成备份信息文件..."
    
    cat > "${TEMP_BACKUP_DIR}/backup_info.txt" << EOF
财务智能Agent系统备份信息
========================

备份时间: $(date)
备份名称: ${BACKUP_NAME}
系统版本: $(cat README.md | grep -E "v[0-9]+\.[0-9]+\.[0-9]+" | head -1 || echo "未知")

备份内容:
- 数据库: MySQL数据库完整备份
- 数据文件: 上传文件、导出文件等
- 配置文件: 环境配置、Docker配置等
- 日志文件: 系统运行日志
- 模型文件: OCR模型、嵌入模型等
- 知识库: 向量数据库和知识文件

系统信息:
- 操作系统: $(uname -a)
- Docker版本: $(docker --version)
- Docker Compose版本: $(docker-compose --version)
- Python版本: $(python --version 2>/dev/null || echo "未安装")

恢复说明:
1. 确保Docker和Docker Compose已安装
2. 解压备份文件到目标目录
3. 修改配置文件中的路径和密码
4. 运行恢复脚本或手动恢复服务

注意事项:
- 备份文件包含敏感信息，请妥善保管
- 恢复前请备份现有数据
- 建议定期执行备份操作
EOF

    log_info "备份信息文件生成完成"
}

# 压缩备份文件
compress_backup() {
    log_info "压缩备份文件..."
    
    cd "${BACKUP_DIR}"
    tar -czf "${BACKUP_NAME}.tar.gz" "${BACKUP_NAME}"
    rm -rf "${BACKUP_NAME}"
    cd - > /dev/null
    
    log_info "备份文件压缩完成: ${BACKUP_DIR}/${BACKUP_NAME}.tar.gz"
}

# 清理旧备份
cleanup_old_backups() {
    log_info "清理旧备份文件..."
    
    # 保留最近7天的备份
    find "${BACKUP_DIR}" -name "finance_agent_backup_*.tar.gz" -mtime +7 -delete
    
    # 保留最近5个备份文件
    cd "${BACKUP_DIR}"
    ls -t finance_agent_backup_*.tar.gz | tail -n +6 | xargs -r rm
    cd - > /dev/null
    
    log_info "旧备份文件清理完成"
}

# 显示备份结果
show_backup_result() {
    log_info "备份完成！"
    echo ""
    echo "==================================="
    echo "备份结果信息"
    echo "==================================="
    echo "备份文件: ${BACKUP_DIR}/${BACKUP_NAME}.tar.gz"
    echo "备份大小: $(du -h "${BACKUP_DIR}/${BACKUP_NAME}.tar.gz" | cut -f1)"
    echo "备份时间: $(date)"
    echo ""
    echo "恢复命令:"
    echo "cd ${BACKUP_DIR}"
    echo "tar -xzf ${BACKUP_NAME}.tar.gz"
    echo "==================================="
}

# 验证备份
verify_backup() {
    log_info "验证备份文件..."
    
    if [ -f "${BACKUP_DIR}/${BACKUP_NAME}.tar.gz" ]; then
        # 检查压缩文件完整性
        if tar -tzf "${BACKUP_DIR}/${BACKUP_NAME}.tar.gz" > /dev/null 2>&1; then
            log_info "备份文件验证通过"
        else
            log_error "备份文件验证失败"
            exit 1
        fi
    else
        log_error "备份文件不存在"
        exit 1
    fi
}

# 主函数
main() {
    log_info "开始财务智能Agent系统数据备份..."
    
    # 检查必要的命令
    if ! command -v docker &> /dev/null; then
        log_error "Docker命令未找到"
        exit 1
    fi
    
    create_backup_dir
    backup_database
    backup_data_files
    backup_config
    backup_logs
    backup_models
    backup_knowledge_base
    generate_backup_info
    compress_backup
    verify_backup
    cleanup_old_backups
    show_backup_result
    
    log_info "数据备份完成！"
}

# 错误处理
trap 'log_error "备份过程中发生错误，请检查日志"; exit 1' ERR

# 执行主函数
main "$@"
