-- 财务智能Agent系统数据库初始化脚本
-- 创建数据库和表结构

-- 设置字符集
SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS finance_agent 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE finance_agent;

-- 企业账套表
CREATE TABLE IF NOT EXISTS enterprises (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '企业ID',
    enterprise_name VARCHAR(255) NOT NULL COMMENT '企业名称',
    unified_social_credit_code VARCHAR(18) UNIQUE COMMENT '统一社会信用代码',
    legal_representative VARCHAR(100) COMMENT '法定代表人',
    registered_capital DECIMAL(20,2) COMMENT '注册资本',
    business_scope TEXT COMMENT '经营范围',
    address VARCHAR(500) COMMENT '注册地址',
    phone VARCHAR(20) COMMENT '联系电话',
    email VARCHAR(100) COMMENT '邮箱',
    tax_identification_number VARCHAR(20) COMMENT '纳税人识别号',
    taxpayer_type ENUM('一般纳税人', '小规模纳税人') DEFAULT '小规模纳税人' COMMENT '纳税人类型',
    industry VARCHAR(100) COMMENT '所属行业',
    status ENUM('active', 'inactive', 'suspended') DEFAULT 'active' COMMENT '状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_enterprise_name (enterprise_name),
    INDEX idx_credit_code (unified_social_credit_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='企业账套信息表';

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID',
    username VARCHAR(50) UNIQUE NOT NULL COMMENT '用户名',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
    email VARCHAR(100) UNIQUE COMMENT '邮箱',
    phone VARCHAR(20) COMMENT '手机号',
    real_name VARCHAR(100) COMMENT '真实姓名',
    role ENUM('admin', 'accountant', 'viewer') DEFAULT 'viewer' COMMENT '角色',
    enterprise_id INT COMMENT '所属企业ID',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否激活',
    last_login_at TIMESTAMP NULL COMMENT '最后登录时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (enterprise_id) REFERENCES enterprises(id) ON DELETE SET NULL,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户信息表';

-- 发票信息表
CREATE TABLE IF NOT EXISTS invoices (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '发票ID',
    invoice_code VARCHAR(12) COMMENT '发票代码',
    invoice_number VARCHAR(8) COMMENT '发票号码',
    invoice_type ENUM('增值税专用发票', '增值税普通发票', '电子发票', '其他') COMMENT '发票类型',
    issue_date DATE COMMENT '开票日期',
    seller_name VARCHAR(255) COMMENT '销售方名称',
    seller_tax_number VARCHAR(20) COMMENT '销售方税号',
    buyer_name VARCHAR(255) COMMENT '购买方名称',
    buyer_tax_number VARCHAR(20) COMMENT '购买方税号',
    total_amount DECIMAL(20,2) NOT NULL COMMENT '价税合计',
    tax_amount DECIMAL(20,2) COMMENT '税额',
    amount_without_tax DECIMAL(20,2) COMMENT '不含税金额',
    tax_rate DECIMAL(5,4) COMMENT '税率',
    commodity_name VARCHAR(500) COMMENT '商品名称',
    specification VARCHAR(200) COMMENT '规格型号',
    unit VARCHAR(50) COMMENT '单位',
    quantity DECIMAL(20,4) COMMENT '数量',
    unit_price DECIMAL(20,4) COMMENT '单价',
    remarks TEXT COMMENT '备注',
    image_path VARCHAR(500) COMMENT '发票图片路径',
    ocr_result JSON COMMENT 'OCR识别结果',
    verification_status ENUM('pending', 'verified', 'rejected') DEFAULT 'pending' COMMENT '验证状态',
    verification_result TEXT COMMENT '验证结果',
    enterprise_id INT NOT NULL COMMENT '企业ID',
    created_by INT COMMENT '创建人ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (enterprise_id) REFERENCES enterprises(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL,
    UNIQUE KEY uk_invoice (invoice_code, invoice_number),
    INDEX idx_enterprise_id (enterprise_id),
    INDEX idx_issue_date (issue_date),
    INDEX idx_verification_status (verification_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='发票信息表';

-- 会计分录表
CREATE TABLE IF NOT EXISTS journal_entries (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '分录ID',
    entry_number VARCHAR(50) NOT NULL COMMENT '分录编号',
    entry_date DATE NOT NULL COMMENT '分录日期',
    description VARCHAR(500) COMMENT '摘要',
    total_amount DECIMAL(20,2) NOT NULL COMMENT '总金额',
    entry_type ENUM('manual', 'auto_generated', 'template') DEFAULT 'manual' COMMENT '分录类型',
    template_name VARCHAR(100) COMMENT '模板名称',
    related_invoice_id INT COMMENT '关联发票ID',
    enterprise_id INT NOT NULL COMMENT '企业ID',
    created_by INT COMMENT '创建人ID',
    approved_by INT COMMENT '审批人ID',
    approved_at TIMESTAMP NULL COMMENT '审批时间',
    status ENUM('draft', 'submitted', 'approved', 'rejected') DEFAULT 'draft' COMMENT '状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (related_invoice_id) REFERENCES invoices(id) ON DELETE SET NULL,
    FOREIGN KEY (enterprise_id) REFERENCES enterprises(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (approved_by) REFERENCES users(id) ON DELETE SET NULL,
    UNIQUE KEY uk_entry_number (entry_number, enterprise_id),
    INDEX idx_enterprise_id (enterprise_id),
    INDEX idx_entry_date (entry_date),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='会计分录主表';

-- 分录明细表
CREATE TABLE IF NOT EXISTS journal_entry_details (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '明细ID',
    entry_id INT NOT NULL COMMENT '分录ID',
    line_number INT NOT NULL COMMENT '行号',
    account_code VARCHAR(20) NOT NULL COMMENT '科目编码',
    account_name VARCHAR(200) NOT NULL COMMENT '科目名称',
    debit_amount DECIMAL(20,2) DEFAULT 0 COMMENT '借方金额',
    credit_amount DECIMAL(20,2) DEFAULT 0 COMMENT '贷方金额',
    description VARCHAR(500) COMMENT '摘要说明',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (entry_id) REFERENCES journal_entries(id) ON DELETE CASCADE,
    INDEX idx_entry_id (entry_id),
    INDEX idx_account_code (account_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='会计分录明细表';

-- 税额计算表
CREATE TABLE IF NOT EXISTS tax_calculations (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '税额计算ID',
    calculation_type ENUM('VAT', 'Corporate_Income_Tax', 'Personal_Income_Tax', 'Other') NOT NULL COMMENT '税种类型',
    calculation_period VARCHAR(20) NOT NULL COMMENT '计算期间',
    tax_base DECIMAL(20,2) NOT NULL COMMENT '计税基础',
    tax_rate DECIMAL(5,4) NOT NULL COMMENT '适用税率',
    tax_amount DECIMAL(20,2) NOT NULL COMMENT '应纳税额',
    tax_paid DECIMAL(20,2) DEFAULT 0 COMMENT '已缴税额',
    tax_deductible DECIMAL(20,2) DEFAULT 0 COMMENT '可抵扣税额',
    calculation_details JSON COMMENT '计算详情',
    enterprise_id INT NOT NULL COMMENT '企业ID',
    created_by INT COMMENT '计算人ID',
    status ENUM('calculated', 'submitted', 'paid') DEFAULT 'calculated' COMMENT '状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (enterprise_id) REFERENCES enterprises(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_enterprise_id (enterprise_id),
    INDEX idx_calculation_type (calculation_type),
    INDEX idx_calculation_period (calculation_period)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='税额计算表';

-- 财务报表表
CREATE TABLE IF NOT EXISTS financial_reports (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '报表ID',
    report_type ENUM('Balance_Sheet', 'Income_Statement', 'Cash_Flow', 'Tax_Return') NOT NULL COMMENT '报表类型',
    report_period VARCHAR(20) NOT NULL COMMENT '报表期间',
    report_name VARCHAR(255) NOT NULL COMMENT '报表名称',
    report_data JSON NOT NULL COMMENT '报表数据',
    file_path VARCHAR(500) COMMENT '报表文件路径',
    file_format ENUM('Excel', 'PDF', 'JSON') DEFAULT 'JSON' COMMENT '文件格式',
    enterprise_id INT NOT NULL COMMENT '企业ID',
    created_by INT COMMENT '创建人ID',
    status ENUM('draft', 'generated', 'exported') DEFAULT 'draft' COMMENT '状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (enterprise_id) REFERENCES enterprises(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_enterprise_id (enterprise_id),
    INDEX idx_report_type (report_type),
    INDEX idx_report_period (report_period)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='财务报表表';

-- 风险预警表
CREATE TABLE IF NOT EXISTS risk_alerts (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '预警ID',
    alert_type ENUM('Missing_Invoice', 'Tax_Abnormal', 'Cash_Flow_Risk', 'Compliance_Risk', 'Other') NOT NULL COMMENT '预警类型',
    alert_level ENUM('low', 'medium', 'high', 'critical') NOT NULL COMMENT '预警级别',
    alert_title VARCHAR(255) NOT NULL COMMENT '预警标题',
    alert_description TEXT NOT NULL COMMENT '预警描述',
    risk_score DECIMAL(5,2) COMMENT '风险评分',
    alert_data JSON COMMENT '预警数据',
    suggestion TEXT COMMENT '处理建议',
    status ENUM('pending', 'processing', 'resolved', 'ignored') DEFAULT 'pending' COMMENT '处理状态',
    enterprise_id INT NOT NULL COMMENT '企业ID',
    created_by INT COMMENT '创建人ID',
    resolved_by INT COMMENT '处理人ID',
    resolved_at TIMESTAMP NULL COMMENT '处理时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (enterprise_id) REFERENCES enterprises(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (resolved_by) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_enterprise_id (enterprise_id),
    INDEX idx_alert_type (alert_type),
    INDEX idx_alert_level (alert_level),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='风险预警表';

-- 操作日志表
CREATE TABLE IF NOT EXISTS operation_logs (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '日志ID',
    user_id INT COMMENT '用户ID',
    enterprise_id INT COMMENT '企业ID',
    operation_type VARCHAR(50) NOT NULL COMMENT '操作类型',
    operation_description TEXT COMMENT '操作描述',
    operation_data JSON COMMENT '操作数据',
    ip_address VARCHAR(45) COMMENT 'IP地址',
    user_agent TEXT COMMENT '用户代理',
    status ENUM('success', 'failure', 'warning') DEFAULT 'success' COMMENT '操作状态',
    error_message TEXT COMMENT '错误信息',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (enterprise_id) REFERENCES enterprises(id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id),
    INDEX idx_enterprise_id (enterprise_id),
    INDEX idx_operation_type (operation_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='操作日志表';

-- 系统配置表
CREATE TABLE IF NOT EXISTS system_configs (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '配置ID',
    config_key VARCHAR(100) UNIQUE NOT NULL COMMENT '配置键',
    config_value TEXT COMMENT '配置值',
    config_type ENUM('string', 'number', 'boolean', 'json') DEFAULT 'string' COMMENT '配置类型',
    description VARCHAR(500) COMMENT '配置描述',
    is_system BOOLEAN DEFAULT FALSE COMMENT '是否系统配置',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_config_key (config_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统配置表';

-- 插入默认系统配置
INSERT INTO system_configs (config_key, config_value, config_type, description, is_system) VALUES
('system_version', '1.0.0', 'string', '系统版本', TRUE),
('max_upload_size', '10485760', 'number', '最大上传文件大小(字节)', TRUE),
('supported_image_formats', '["jpg", "jpeg", "png", "pdf"]', 'json', '支持的图片格式', TRUE),
('default_tax_rate_vat', '0.13', 'number', '默认增值税税率', FALSE),
('risk_check_enabled', 'true', 'boolean', '是否启用风险检查', FALSE),
('backup_retention_days', '7', 'number', '备份保留天数', TRUE),
('session_timeout', '1800', 'number', '会话超时时间(秒)', TRUE)
ON DUPLICATE KEY UPDATE config_value = VALUES(config_value);

-- 插入默认管理员用户（密码: admin123）
INSERT INTO users (username, password_hash, email, real_name, role, is_active) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6ukx.LFvOa', 'admin@example.com', '系统管理员', 'admin', TRUE)
ON DUPLICATE KEY UPDATE password_hash = VALUES(password_hash);

-- 创建索引优化查询性能
CREATE INDEX idx_invoices_enterprise_date ON invoices(enterprise_id, issue_date);
CREATE INDEX idx_journal_entries_enterprise_date ON journal_entries(enterprise_id, entry_date);
CREATE INDEX idx_tax_calculations_enterprise_type_period ON tax_calculations(enterprise_id, calculation_type, calculation_period);
CREATE INDEX idx_risk_alerts_enterprise_level_status ON risk_alerts(enterprise_id, alert_level, status);

-- 重置外键检查
SET FOREIGN_KEY_CHECKS = 1;

-- 显示创建结果
SELECT 'Database initialization completed successfully!' as message;
