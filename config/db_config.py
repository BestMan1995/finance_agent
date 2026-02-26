"""
数据库配置模块
提供数据库连接和表名映射配置
"""

import os
from typing import Dict, Any, Optional
from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .base_config import BaseConfig


class DatabaseConfig:
    """数据库配置类"""
    
    # 基础连接配置
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    DB_NAME: str = os.getenv("DB_NAME", "finance_agent")
    DB_CHARSET: str = os.getenv("DB_CHARSET", "utf8mb4")
    
    # 连接池配置
    DB_POOL_SIZE: int = int(os.getenv("DB_POOL_SIZE", "10"))
    DB_MAX_OVERFLOW: int = int(os.getenv("DB_MAX_OVERFLOW", "20"))
    DB_POOL_TIMEOUT: int = int(os.getenv("DB_POOL_TIMEOUT", "30"))
    DB_POOL_RECYCLE: int = int(os.getenv("DB_POOL_RECYCLE", "3600"))
    
    # 表名映射
    TABLE_MAPPING: Dict[str, str] = {
        # 企业相关
        "enterprises": "enterprises",
        "users": "users",
        
        # 发票相关
        "invoices": "invoices",
        
        # 会计分录相关
        "journal_entries": "journal_entries",
        "journal_entry_details": "journal_entry_details",
        
        # 税务相关
        "tax_calculations": "tax_calculations",
        
        # 报表相关
        "financial_reports": "financial_reports",
        
        # 风控相关
        "risk_alerts": "risk_alerts",
        
        # 系统相关
        "operation_logs": "operation_logs",
        "system_configs": "system_configs",
    }
    
    # 字段映射（用于兼容不同版本）
    FIELD_MAPPING: Dict[str, Dict[str, str]] = {
        "invoices": {
            "invoice_code": "invoice_code",
            "invoice_number": "invoice_number",
            "total_amount": "total_amount",
            "tax_amount": "tax_amount",
            "issue_date": "issue_date",
        },
        "journal_entries": {
            "entry_number": "entry_number",
            "entry_date": "entry_date",
            "total_amount": "total_amount",
            "description": "description",
        },
        "tax_calculations": {
            "calculation_type": "calculation_type",
            "tax_amount": "tax_amount",
            "tax_base": "tax_base",
            "tax_rate": "tax_rate",
        }
    }
    
    # 索引配置
    INDEX_CONFIG: Dict[str, list] = {
        "enterprises": [
            {"name": "idx_enterprise_name", "columns": ["enterprise_name"]},
            {"name": "idx_credit_code", "columns": ["unified_social_credit_code"]},
        ],
        "invoices": [
            {"name": "idx_invoices_enterprise_date", "columns": ["enterprise_id", "issue_date"]},
            {"name": "idx_verification_status", "columns": ["verification_status"]},
        ],
        "journal_entries": [
            {"name": "idx_journal_entries_enterprise_date", "columns": ["enterprise_id", "entry_date"]},
            {"name": "idx_status", "columns": ["status"]},
        ],
        "tax_calculations": [
            {"name": "idx_tax_calculations_enterprise_type_period", "columns": ["enterprise_id", "calculation_type", "calculation_period"]},
        ],
        "risk_alerts": [
            {"name": "idx_risk_alerts_enterprise_level_status", "columns": ["enterprise_id", "alert_level", "status"]},
        ],
    }
    
    @classmethod
    def get_database_url(cls, driver: str = "mysql+pymysql") -> str:
        """获取数据库连接URL"""
        return f"{driver}://{cls.DB_USER}:{cls.DB_PASSWORD}@{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}?charset={cls.DB_CHARSET}"
    
    @classmethod
    def get_engine_config(cls) -> Dict[str, Any]:
        """获取数据库引擎配置"""
        return {
            "pool_size": cls.DB_POOL_SIZE,
            "max_overflow": cls.DB_MAX_OVERFLOW,
            "pool_timeout": cls.DB_POOL_TIMEOUT,
            "pool_recycle": cls.DB_POOL_RECYCLE,
            "pool_pre_ping": True,
            "echo": BaseConfig.DEBUG,
        }
    
    @classmethod
    def create_engine(cls, driver: str = "mysql+pymysql"):
        """创建数据库引擎"""
        from sqlalchemy import create_engine
        
        url = cls.get_database_url(driver)
        config = cls.get_engine_config()
        
        return create_engine(url, **config)
    
    @classmethod
    def create_session_factory(cls, driver: str = "mysql+pymysql"):
        """创建会话工厂"""
        engine = cls.create_engine(driver)
        return sessionmaker(bind=engine)
    
    @classmethod
    def get_table_name(cls, model_name: str) -> str:
        """获取表名"""
        return cls.TABLE_MAPPING.get(model_name, model_name)
    
    @classmethod
    def get_field_name(cls, table_name: str, field_name: str) -> str:
        """获取字段名"""
        table_mapping = cls.FIELD_MAPPING.get(table_name, {})
        return table_mapping.get(field_name, field_name)
    
    @classmethod
    def validate_connection(cls) -> bool:
        """验证数据库连接"""
        try:
            engine = cls.create_engine()
            with engine.connect() as conn:
                conn.execute("SELECT 1")
            return True
        except Exception as e:
            print(f"数据库连接验证失败: {e}")
            return False
    
    @classmethod
    def get_connection_info(cls) -> Dict[str, Any]:
        """获取连接信息（隐藏敏感信息）"""
        return {
            "host": cls.DB_HOST,
            "port": cls.DB_PORT,
            "user": cls.DB_USER,
            "database": cls.DB_NAME,
            "charset": cls.DB_CHARSET,
            "pool_size": cls.DB_POOL_SIZE,
            "max_overflow": cls.DB_MAX_OVERFLOW,
        }


# 数据库基类
Base = declarative_base()
metadata = MetaData()


# 全局数据库引擎和会话
engine: Optional[Any] = None
SessionLocal: Optional[Any] = None


def init_database(driver: str = "mysql+pymysql"):
    """初始化数据库连接"""
    global engine, SessionLocal
    
    engine = DatabaseConfig.create_engine(driver)
    SessionLocal = DatabaseConfig.create_session_factory(driver)
    
    return engine, SessionLocal


def get_db_session():
    """获取数据库会话"""
    if SessionLocal is None:
        init_database()
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """创建所有表"""
    if engine is None:
        init_database()
    
    Base.metadata.create_all(bind=engine)


def drop_tables():
    """删除所有表"""
    if engine is None:
        init_database()
    
    Base.metadata.drop_all(bind=engine)


# 数据库操作上下文管理器
class DatabaseContext:
    """数据库操作上下文管理器"""
    
    def __init__(self, session=None):
        self.session = session or SessionLocal()
        self.should_close = session is None
    
    def __enter__(self):
        return self.session
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is None:
                self.session.commit()
            else:
                self.session.rollback()
        finally:
            if self.should_close:
                self.session.close()


# 数据库健康检查
def health_check() -> Dict[str, Any]:
    """数据库健康检查"""
    try:
        with DatabaseContext() as session:
            result = session.execute("SELECT 1 as health_check")
            health_status = result.fetchone()[0] == 1
            
            return {
                "status": "healthy" if health_status else "unhealthy",
                "connection_info": DatabaseConfig.get_connection_info(),
                "timestamp": str(session.execute("SELECT NOW()").fetchone()[0])
            }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "connection_info": DatabaseConfig.get_connection_info()
        }
