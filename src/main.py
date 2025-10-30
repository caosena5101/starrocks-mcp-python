#!/usr/bin/env python3
"""
StarRocks MCP Server
基于Python的MCP服务器，用于访问StarRocks数据库
"""

import asyncio
import logging
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.server.models import InitializationOptions
import mcp.server.stdio
import mcp.types as types
from mcp.server import Server

# 导入自定义模块
from config.settings import settings
from database.connection import db_connection
from tools.query import execute_query
from tools.dml import execute_dml, batch_insert
from tools.metadata import get_databases, get_tables, get_table_info, get_table_stats

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger(__name__)


async def main():
    """主函数"""
    
    # 创建MCP服务器
    server = Server("starrocks-mcp-server")
    
    # 注册查询工具
    @server.list_tools()
    async def handle_list_tools() -> list[types.Tool]:
        """列出所有可用工具"""
        return [
            types.Tool(
                name="execute_query",
                description="执行SQL查询语句，支持SELECT查询",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "要执行的SQL查询语句"
                        }
                    },
                    "required": ["query"]
                }
            ),
            types.Tool(
                name="execute_dml",
                description="执行DML操作语句，支持INSERT、UPDATE、DELETE",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "要执行的DML语句"
                        }
                    },
                    "required": ["query"]
                }
            ),
            types.Tool(
                name="batch_insert",
                description="批量插入数据到指定表",
                inputSchema={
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
                }
            ),
            types.Tool(
                name="get_databases",
                description="获取所有数据库列表",
                inputSchema={
                    "type": "object",
                    "properties": {}
                }
            ),
            types.Tool(
                name="get_tables",
                description="获取指定数据库或当前数据库的表列表",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "database": {
                            "type": "string",
                            "description": "数据库名（可选，默认为当前数据库）"
                        }
                    }
                }
            ),
            types.Tool(
                name="get_table_info",
                description="获取表的结构信息",
                inputSchema={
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
                }
            ),
            types.Tool(
                name="get_table_stats",
                description="获取表的统计信息（行数、大小等）",
                inputSchema={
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
                }
            )
        ]
    
    # 处理工具调用
    @server.call_tool()
    async def handle_call_tool(
        name: str, arguments: dict | None
    ) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
        """处理工具调用"""
        if name == "execute_query":
            return await execute_query(arguments or {})
        elif name == "execute_dml":
            return await execute_dml(arguments or {})
        elif name == "batch_insert":
            return await batch_insert(arguments or {})
        elif name == "get_databases":
            return await get_databases(arguments or {})
        elif name == "get_tables":
            return await get_tables(arguments or {})
        elif name == "get_table_info":
            return await get_table_info(arguments or {})
        elif name == "get_table_stats":
            return await get_table_stats(arguments or {})
        else:
            return [types.TextContent(type="text", text=f"未知工具: {name}")]
    
    # 测试数据库连接
    logger.info("正在测试数据库连接...")
    if db_connection.test_connection():
        logger.info("数据库连接测试成功")
    else:
        logger.error("数据库连接测试失败")
        sys.exit(1)
    
    # 启动服务器
    logger.info("StarRocks MCP服务器启动中...")
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="starrocks-mcp-server",
                server_version="1.0.0",
                capabilities=types.ServerCapabilities(
                    tools=types.ToolsCapability(listChanged=False)
                )
            )
        )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("服务器被用户中断")
    except Exception as e:
        logger.error(f"服务器运行错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)