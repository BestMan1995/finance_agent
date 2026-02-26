# 财务智能Agent系统

## 项目概述

基于大语言模型的智能财务处理系统，集成发票OCR识别、会计分录自动生成、多税种计算、财务报表生成和风险预警等功能。

## 核心功能

- 🧾 **发票智能解析**：基于PaddleOCR的发票信息自动提取和校验
- 📊 **会计分录生成**：智能匹配会计准则，自动生成合规分录
- 💰 **多税种计算**：支持增值税、个人所得税、企业所得税等税种计算
- 📈 **财务报表生成**：自动生成利润表、资产负债表、税务申报表
- ⚠️ **风险预警系统**：实时监控财务风险，提供预警提示
- 🤖 **AI智能调度**：基于LangChain的任务规划和工具调用

## 技术架构

```
├── agent_core/          # Agent智能调度层（核心大脑）
├── tools/               # 工具执行层（核心功能落地）
├── knowledge_base/      # 知识库层
├── data_layer/          # 数据存储层
├── auth/                # 权限与安全模块
├── frontend/            # 交互展示层
└── utils/               # 全局通用工具
```

## 快速开始

### 环境要求

- Python 3.8+
- MySQL 8.0+
- Docker & Docker Compose
- Ollama (用于本地大模型部署)

### 安装部署

1. **克隆项目**
```bash
git clone <repository-url>
cd finance_agent
```

2. **环境配置**
```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库连接、模型路径等
```

3. **Docker部署**
```bash
docker-compose up -d
```

4. **本地开发**
```bash
pip install -r requirements.txt
streamlit run frontend/main.py
```

### 离线部署

```bash
# 使用离线部署脚本
bash deploy/offline_deploy.sh
```

## 使用说明

### 发票处理
1. 上传发票图片（支持JPG、PNG格式）
2. 系统自动OCR识别并提取关键信息
3. 校验发票信息并去重
4. 生成对应会计分录

### 税额计算
1. 选择税种（增值税/个税/企业所得税）
2. 输入计税基础数据
3. 系统自动计算税额
4. 生成税务申报表

### 报表生成
1. 选择报表类型和期间
2. 系统自动汇总数据
3. 生成Excel/PDF格式报表
4. 支持导出和打印

## 配置说明

### 环境变量配置

```env
# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=finance_agent

# 大模型配置
OLLAMA_BASE_URL=http://localhost:11434
MODEL_NAME=qwen2:7b

# 文件路径配置
UPLOAD_PATH=./data/uploads
EXPORT_PATH=./data/exports

# 系统配置
DEBUG=False
LOG_LEVEL=INFO
```

### 数据库初始化

```bash
# 执行数据库初始化脚本
mysql -u root -p < deploy/init_db.sql
```

## API文档

系统提供RESTful API接口，支持：

- 发票上传和解析
- 分录生成和查询
- 税额计算
- 报表生成
- 风险预警

详细API文档请参考：`docs/api.md`

## 开发指南

### 添加新工具

1. 在 `tools/` 目录下创建新模块
2. 实现标准接口类
3. 在 `agent_core/tool_caller.py` 中注册
4. 添加相应的测试用例

### 扩展知识库

1. 更新 `knowledge_base/data/` 下的数据文件
2. 重新构建向量索引
3. 更新相关配置

## 测试

```bash
# 运行所有测试
pytest tests/

# 运行特定模块测试
pytest tests/test_tools/

# 端到端测试
pytest tests/test_e2e/
```

## 备份与恢复

```bash
# 数据备份
bash deploy/backup_script.sh

# 数据恢复
mysql -u root -p finance_agent < backup.sql
```

## 常见问题

### OCR识别准确率低
- 确保发票图片清晰
- 检查图片格式是否支持
- 调整OCR模型参数

### 大模型响应慢
- 检查Ollama服务状态
- 考虑使用更小的模型
- 优化提示词长度

### 数据库连接失败
- 检查数据库服务状态
- 验证连接配置
- 确认网络连通性

## 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交代码变更
4. 创建Pull Request

## 许可证

本项目采用 MIT 许可证，详情请参考 `LICENSE` 文件。

## 联系方式

- 项目维护者：[维护者姓名]
- 邮箱：[联系邮箱]
- 问题反馈：[Issues链接]

## 更新日志

### v1.0.0 (2024-XX-XX)
- 初始版本发布
- 实现核心功能模块
- 完成Docker部署支持
