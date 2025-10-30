from mcp.server.models import InitializationOptions
import mcp.server.stdio
import mcp.types as types
from typing import Any, List, Dict, Optional
import logging
from src.database.connection import db_connection

logger = logging.getLogger(__name__)


async def get_databases(
    arguments: Dict[str, Any]
) -> List[types.TextContent]:
    """获取数据库列表工具"""
    
    try:
        # 查询所有数据库
        query = "SHOW DATABASES"
        result = db_connection.execute_query(query)
        
        databases = [row['Database'] for row in result]
        
        return [
            types.TextContent(
                type="text",
                text=f"数据库列表:\n" + "\n".join([f"- {db}" for db in databases])
            )
        ]
        
    except Exception as e:
        logger.error(f"获取数据库列表失败: {e}")
        return [
            types.TextContent(
                type="text",
                text=f"获取数据库列表失败: {str(e)}"
            )
        ]


async def get_tables(
    arguments: Dict[str, Any]
) -> List[types.TextContent]:
    """获取表列表工具"""
    
    database = arguments.get("database")
    
    try:
        if database:
            # 查询指定数据库的表
            query = f"SHOW TABLES FROM {database}"
        else:
            # 查询当前数据库的表
            query = "SHOW TABLES"
        
        result = db_connection.execute_query(query)
        
        if not result:
            return [
                types.TextContent(
                    type="text",
                    text="未找到任何表"
                )
            ]
        
        # 提取表名
        table_key = list(result[0].keys())[0]  # 获取第一个键名
        tables = [row[table_key] for row in result]
        
        db_info = f"数据库 {database}" if database else "当前数据库"
        return [
            types.TextContent(
                type="text",
                text=f"{db_info}的表列表:\n" + "\n".join([f"- {table}" for table in tables])
            )
        ]
        
    except Exception as e:
        logger.error(f"获取表列表失败: {e}")
        return [
            types.TextContent(
                type="text",
                text=f"获取表列表失败: {str(e)}"
            )
        ]


async def get_table_info(
    arguments: Dict[str, Any]
) -> List[types.TextContent]:
    """获取表结构信息工具"""
    
    table = arguments.get("table")
    database = arguments.get("database")
    
    if not table:
        return [
            types.TextContent(
                type="text",
                text="错误: 缺少表名"
            )
        ]
    
    try:
        # 构建查询语句
        if database:
            query = f"DESCRIBE {database}.{table}"
        else:
            query = f"DESCRIBE {table}"
        
        result = db_connection.execute_query(query)
        
        if not result:
            return [
                types.TextContent(
                    type="text",
                    text=f"表 {table} 不存在或没有字段信息"
                )
            ]
        
        # 格式化表结构信息
        table_info = []
        for row in result:
            field_info = f"字段: {row['Field']}, 类型: {row['Type']}, 是否为空: {row['Null']}"
            if 'Key' in row and row['Key']:
                field_info += f", 键: {row['Key']}"
            if 'Default' in row and row['Default'] is not None:
                field_info += f", 默认值: {row['Default']}"
            table_info.append(field_info)
        
        db_info = f"数据库 {database}" if database else "当前数据库"
        return [
            types.TextContent(
                type="text",
                text=f"{db_info}的表 {table} 结构:\n" + "\n".join(table_info)
            )
        ]
        
    except Exception as e:
        logger.error(f"获取表结构信息失败: {e}")
        return [
            types.TextContent(
                type="text",
                text=f"获取表结构信息失败: {str(e)}"
            )
        ]


async def get_table_stats(
    arguments: Dict[str, Any]
) -> List[types.TextContent]:
    """获取表统计信息工具"""
    
    table = arguments.get("table")
    database = arguments.get("database")
    
    if not table:
        return [
            types.TextContent(
                type="text",
                text="错误: 缺少表名"
            )
        ]
    
    try:
        # 构建表名
        table_name = f"{database}.{table}" if database else table
        
        # 查询表行数
        count_query = f"SELECT COUNT(*) as row_count FROM {table_name}"
        count_result = db_connection.execute_query(count_query)
        row_count = count_result[0]['row_count'] if count_result else 0
        
        # 查询表大小信息（StarRocks特定）
        size_query = f"""
        SELECT 
            SUM(data_size) as total_size,
            SUM(row_count) as total_rows
        FROM information_schema.table_statistics 
        WHERE table_name = '{table}'
        """
        
        try:
            size_result = db_connection.execute_query(size_query)
            if size_result and size_result[0]['total_size']:
                total_size = size_result[0]['total_size']
                total_rows = size_result[0]['total_rows']
            else:
                total_size = "未知"
                total_rows = "未知"
        except:
            total_size = "未知"
            total_rows = "未知"
        
        stats_info = [
            f"表名: {table_name}",
            f"行数: {row_count}",
            f"总大小: {total_size}",
            f"统计行数: {total_rows}"
        ]
        
        return [
            types.TextContent(
                type="text",
                text="表统计信息:\n" + "\n".join(stats_info)
            )
        ]
        
    except Exception as e:
        logger.error(f"获取表统计信息失败: {e}")
        return [
            types.TextContent(
                type="text",
                text=f"获取表统计信息失败: {str(e)}"
            )
        ]


def register_metadata_tools(server):
    """注册元数据相关的工具"""
    
    server.add_tool(
        name="get_databases",
        description="获取所有数据库列表",
        parameters={
            "type": "object",
            "properties": {}
        },
        callback=get_databases
    )
    
    server.add_tool(
        name="get_tables",
        description="获取指定数据库或当前数据库的表列表",
        parameters={
            "type": "object",
            "properties": {
                "database": {
                    "type": "string",
                    "description": "数据库名（可选，默认为当前数据库）"
                }
            }
        },
        callback=get_tables
    )
    
    server.add_tool(
        name="get_table_info",
        description="获取表的结构信息",
        parameters={
            "type": "object",
            "properties": {
                "table": {
                    "type": "string",
                    "description": "表名"
                },
                "database": {
                    "type": "string",
                    "description": "数据库名（可选）"
                }
            },
            "required": ["table"]
        },
        callback=get_table_info
    )
    
    server.add_tool(
        name="get_table_stats",
        description="获取表的统计信息（行数、大小等）",
        parameters={
            "type": "object",
            "properties": {
                "table": {
                    "type": "string",
                    "description": "表名"
                },
                "database": {
                    "type": "string",
                    "description": "数据库名（可选）"
                }
            },
            "required": ["table"]
        },
        callback=get_table_stats
    )