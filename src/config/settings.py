import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    """数据库连接配置"""
    
    starrocks_host: str = Field(..., alias="STARROCKS_HOST")
    starrocks_port: int = Field(9030, alias="STARROCKS_PORT")
    starrocks_user: str = Field(..., alias="STARROCKS_USER")
    starrocks_password: str = Field(..., alias="STARROCKS_PASSWORD")
    starrocks_database: Optional[str] = Field(None, alias="STARROCKS_DATABASE")
    
    # 连接池配置
    starrocks_pool_size: int = Field(5, alias="STARROCKS_POOL_SIZE")
    starrocks_pool_recycle: int = Field(3600, alias="STARROCKS_POOL_RECYCLE")
    starrocks_pool_timeout: int = Field(30, alias="STARROCKS_POOL_TIMEOUT")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        populate_by_name = True


def get_database_settings() -> DatabaseSettings:
    """获取数据库配置"""
    return DatabaseSettings()


# 全局配置实例
settings = get_database_settings()