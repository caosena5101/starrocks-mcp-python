import mysql.connector
from mysql.connector import Error, pooling
from typing import Optional, Dict, Any, List
import logging
from src.config.settings import settings

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """数据库连接管理类"""
    
    def __init__(self):
        self.pool: Optional[pooling.MySQLConnectionPool] = None
        self._setup_pool()
    
    def _setup_pool(self):
        """设置连接池"""
        try:
            pool_config = {
                'pool_name': 'starrocks_pool',
                'pool_size': settings.starrocks_pool_size,
                'pool_reset_session': True,
                'host': settings.starrocks_host,
                'port': settings.starrocks_port,
                'user': settings.starrocks_user,
                'password': settings.starrocks_password,
                'database': settings.starrocks_database,
                'autocommit': True,
                'charset': 'utf8mb4',
                'use_unicode': True,
                'connect_timeout': 30
            }
            
            self.pool = pooling.MySQLConnectionPool(**pool_config)
            logger.info(f"数据库连接池创建成功，大小: {settings.starrocks_pool_size}")
            
        except Error as e:
            logger.error(f"创建数据库连接池失败: {e}")
            raise
    
    def get_connection(self):
        """从连接池获取连接"""
        try:
            if self.pool is None:
                self._setup_pool()
            
            connection = self.pool.get_connection()
            return connection
            
        except Error as e:
            logger.error(f"获取数据库连接失败: {e}")
            raise
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """执行查询并返回结果"""
        connection = None
        cursor = None
        
        try:
            connection = self.get_connection()
            cursor = connection.cursor(dictionary=True)
            
            cursor.execute(query, params or ())
            result = cursor.fetchall()
            
            return result
            
        except Error as e:
            logger.error(f"执行查询失败: {e}")
            raise
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def execute_dml(self, query: str, params: Optional[tuple] = None) -> int:
        """执行DML操作并返回影响的行数"""
        connection = None
        cursor = None
        
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            
            cursor.execute(query, params or ())
            affected_rows = cursor.rowcount
            
            connection.commit()
            return affected_rows
            
        except Error as e:
            if connection:
                connection.rollback()
            logger.error(f"执行DML操作失败: {e}")
            raise
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def test_connection(self) -> bool:
        """测试数据库连接"""
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchall()  # 确保读取结果
            cursor.close()
            connection.close()
            return True
        except Error as e:
            logger.error(f"数据库连接测试失败: {e}")
            return False


# 全局数据库连接实例
db_connection = DatabaseConnection()