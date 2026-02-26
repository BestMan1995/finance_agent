"""
基础配置模块
提供系统基础配置参数
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class BaseConfig:
    """基础配置类"""
    
    # 项目基础信息
    PROJECT_NAME = "财务智能Agent系统"
    PROJECT_VERSION = "1.0.0"
    PROJECT_DESCRIPTION = "基于大语言模型的智能财务处理系统"
    
    # 调试模式
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # 日志配置
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_PATH: str = os.getenv("LOG_PATH", "./logs")
    
    # 安全配置
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your_secret_key_here_change_in_production")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    
    # 文件路径配置
    BASE_DIR: Path = Path(__file__).parent.parent
    UPLOAD_PATH: str = os.getenv("UPLOAD_PATH", "./data/uploads")
    EXPORT_PATH: str = os.getenv("EXPORT_PATH", "./data/exports")
    TEMP_PATH: str = os.getenv("TEMP_PATH", "./data/temp")
    
    # 大模型配置
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "qwen2:7b")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "bge-large-zh")
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "4096"))
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.1"))
    
    # Redis配置
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))
    REDIS_PASSWORD: Optional[str] = os.getenv("REDIS_PASSWORD")
    
    # 系统限制配置
    MAX_UPLOAD_SIZE: int = int(os.getenv("MAX_UPLOAD_SIZE", "10485760"))  # 10MB
    SUPPORTED_IMAGE_FORMATS: list = ["jpg", "jpeg", "png", "pdf"]
    MAX_CONCURRENT_TASKS: int = int(os.getenv("MAX_CONCURRENT_TASKS", "10"))
    
    # 缓存配置
    CACHE_TTL: int = 3600  # 1小时
    SESSION_TIMEOUT: int = int(os.getenv("SESSION_TIMEOUT", "1800"))  # 30分钟
    
    # 任务队列配置
    CELERY_BROKER_URL: str = f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
    CELERY_RESULT_BACKEND: str = f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
    
    # API配置
    API_PREFIX: str = "/api/v1"
    API_DOCS_URL: str = "/docs"
    API_REDOC_URL: str = "/redoc"
    
    # 邮件配置
    SMTP_HOST: Optional[str] = os.getenv("SMTP_HOST")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: Optional[str] = os.getenv("SMTP_USER")
    SMTP_PASSWORD: Optional[str] = os.getenv("SMTP_PASSWORD")
    SMTP_TLS: bool = os.getenv("SMTP_TLS", "True").lower() == "true"
    
    # 第三方API配置
    BAIDU_API_KEY: Optional[str] = os.getenv("BAIDU_API_KEY")
    BAIDU_SECRET_KEY: Optional[str] = os.getenv("BAIDU_SECRET_KEY")
    
    # Docker配置
    CONTAINER_NAME: str = os.getenv("CONTAINER_NAME", "finance_agent")
    CONTAINER_PORT: int = int(os.getenv("CONTAINER_PORT", "8501"))
    HOST_PORT: int = int(os.getenv("HOST_PORT", "8501"))
    
    @classmethod
    def get_config_dict(cls) -> Dict[str, Any]:
        """获取配置字典"""
        config = {}
        for key in dir(cls):
            if not key.startswith('_') and not callable(getattr(cls, key)):
                value = getattr(cls, key)
                if not isinstance(value, (type, Path)):
                    config[key] = value
        return config
    
    @classmethod
    def validate_config(cls) -> bool:
        """验证配置完整性"""
        required_configs = [
            "SECRET_KEY",
            "OLLAMA_BASE_URL",
            "MODEL_NAME"
        ]
        
        missing_configs = []
        for config_name in required_configs:
            value = getattr(cls, config_name, None)
            if value is None or (isinstance(value, str) and value.startswith("your_")):
                missing_configs.append(config_name)
        
        if missing_configs:
            print(f"缺少必要配置: {', '.join(missing_configs)}")
            return False
        
        return True
    
    @classmethod
    def create_directories(cls) -> None:
        """创建必要的目录"""
        directories = [
            cls.UPLOAD_PATH,
            cls.EXPORT_PATH,
            cls.TEMP_PATH,
            cls.LOG_PATH
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_redis_url(cls) -> str:
        """获取Redis连接URL"""
        if cls.REDIS_PASSWORD:
            return f"redis://:{cls.REDIS_PASSWORD}@{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"
        return f"redis://{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"
    
    @classmethod
    def is_production(cls) -> bool:
        """判断是否为生产环境"""
        return not cls.DEBUG and cls.SECRET_KEY != "your_secret_key_here_change_in_production"


class DevelopmentConfig(BaseConfig):
    """开发环境配置"""
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    MAX_CONCURRENT_TASKS = 5


class TestingConfig(BaseConfig):
    """测试环境配置"""
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    TESTING = True
    MAX_UPLOAD_SIZE = 5242880  # 5MB
    MAX_CONCURRENT_TASKS = 2


class ProductionConfig(BaseConfig):
    """生产环境配置"""
    DEBUG = False
    LOG_LEVEL = "WARNING"
    SESSION_TIMEOUT = 900  # 15分钟
    MAX_CONCURRENT_TASKS = 20


# 配置映射
config_mapping = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig
}


def get_config(env: str = "default") -> BaseConfig:
    """根据环境获取配置"""
    return config_mapping.get(env, DevelopmentConfig)
