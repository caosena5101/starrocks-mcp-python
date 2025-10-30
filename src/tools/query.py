from mcp.server.models import InitializationOptions
import mcp.server.stdio
import mcp.types as types
from typing import Any, List, Dict
import logging
from src.database.connection import db_connection

logger = logging.getLogger(__name__)


async def execute_query(
    arguments: Dict[str, Any]
) -> List[types.TextContent]:
    """执行SQL查询工具"""
    
    query = arguments.get("query")
    if not query:
        return [
            types.TextContent(
                type="text",
                text="错误: 缺少查询语句"
            )
        ]
    
    try:
        # 执行查询
        result = db_connection.execute_query(query)
        
        # 格式化结果
        if not result:
            return [
                types.TextContent(
                    type="text",
                    text="查询成功，但未返回任何数据"
                )
            ]
        
        # 将结果转换为JSON字符串
        import json
        result_text = json.dumps(result, ensure_ascii=False, indent=2)
        
        return [
            types.TextContent(
                type="text",
                text=f"查询成功，返回 {len(result)} 条记录:\n{result_text}"
            )
        ]
        
    except Exception as e:
        logger.error(f"执行查询失败: {e}")
        return [
            types.TextContent(
                type="text",
                text=f"查询执行失败: {str(e)}"
            )
        ]


def register_query_tools(server):
    """注册查询相关的工具"""
    
    server.add_tool(
        name="execute_query",
        description="执行SQL查询语句，支持SELECT查询",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "要执行的SQL查询语句"
                }
            },
            "required": ["query"]
        },
        callback=execute_query
    )