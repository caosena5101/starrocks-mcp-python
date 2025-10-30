from mcp.server.models import InitializationOptions
import mcp.server.stdio
import mcp.types as types
from typing import Any, List, Dict
import logging
from src.database.connection import db_connection

logger = logging.getLogger(__name__)


async def execute_dml(
    arguments: Dict[str, Any]
) -> List[types.TextContent]:
    """执行DML操作工具"""
    
    query = arguments.get("query")
    if not query:
        return [
            types.TextContent(
                type="text",
                text="错误: 缺少DML语句"
            )
        ]
    
    try:
        # 执行DML操作
        affected_rows = db_connection.execute_dml(query)
        
        return [
            types.TextContent(
                type="text",
                text=f"DML操作成功，影响 {affected_rows} 行数据"
            )
        ]
        
    except Exception as e:
        logger.error(f"执行DML操作失败: {e}")
        return [
            types.TextContent(
                type="text",
                text=f"DML操作失败: {str(e)}"
            )
        ]


async def batch_insert(
    arguments: Dict[str, Any]
) -> List[types.TextContent]:
    """批量插入数据工具"""
    
    table = arguments.get("table")
    data = arguments.get("data")
    
    if not table or not data:
        return [
            types.TextContent(
                type="text",
                text="错误: 缺少表名或数据"
            )
        ]
    
    try:
        # 构建批量插入语句
        if not isinstance(data, list):
            return [
                types.TextContent(
                    type="text",
                    text="错误: 数据必须是列表格式"
                )
            ]
        
        if not data:
            return [
                types.TextContent(
                    type="text",
                    text="错误: 数据列表为空"
                )
            ]
        
        # 获取列名
        first_row = data[0]
        if not isinstance(first_row, dict):
            return [
                types.TextContent(
                    type="text",
                    text="错误: 数据行必须是字典格式"
                )
            ]
        
        columns = list(first_row.keys())
        placeholders = ', '.join(['%s'] * len(columns))
        column_names = ', '.join(columns)
        
        # 构建插入语句
        query = f"INSERT INTO {table} ({column_names}) VALUES ({placeholders})"
        
        # 准备数据
        values = [tuple(row[col] for col in columns) for row in data]
        
        # 执行批量插入
        connection = db_connection.get_connection()
        cursor = connection.cursor()
        
        try:
            cursor.executemany(query, values)
            connection.commit()
            affected_rows = cursor.rowcount
            
            return [
                types.TextContent(
                    type="text",
                    text=f"批量插入成功，插入 {affected_rows} 行数据到表 {table}"
                )
            ]
            
        finally:
            cursor.close()
            connection.close()
        
    except Exception as e:
        logger.error(f"批量插入失败: {e}")
        return [
            types.TextContent(
                type="text",
                text=f"批量插入失败: {str(e)}"
            )
        ]


def register_dml_tools(server):
    """注册DML相关的工具"""
    
    server.add_tool(
        name="execute_dml",
        description="执行DML操作语句，支持INSERT、UPDATE、DELETE",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "要执行的DML语句"
                }
            },
            "required": ["query"]
        },
        callback=execute_dml
    )
    
    server.add_tool(
        name="batch_insert",
        description="批量插入数据到指定表",
        parameters={
            "type": "object",
            "properties": {
                "table": {
                    "type": "string",
                    "description": "目标表名"
                },
                "data": {
                    "type": "array",
                    "description": "要插入的数据列表，每行数据为字典格式",
                    "items": {
                        "type": "object"
                    }
                }
            },
            "required": ["table", "data"]
        },
        callback=batch_insert
    )