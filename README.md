# StarRocks MCP Server

一个基于Python的MCP服务器，用于访问StarRocks、Mysql、Doris数据库。

## 功能特性

- SQL查询执行
- 数据操作（INSERT/UPDATE/DELETE）
- 数据库元数据查询
- 连接池管理
- 错误处理和重连机制

## 安装依赖

```bash
pip install -r requirements.txt
```

## 环境变量配置

```bash
STARROCKS_HOST=your-host
STARROCKS_PORT=9030
STARROCKS_USER=your-username
STARROCKS_PASSWORD=your-password
STARROCKS_DATABASE=your-database
```

## 使用方法

1. 配置环境变量
2. 运行MCP服务器：
   ```bash
   python src/main.py
   ```

## MCP配置

在MCP设置文件中添加：

```json
{
  "mcpServers": {
    "starrocks": {
      "command": "python",
      "args": ["/path/to/starrocks-mcp-python/src/main.py"],
      "env": {
        "STARROCKS_HOST": "your-host",
        "STARROCKS_PORT": "9030",
        "STARROCKS_USER": "your-username",
        "STARROCKS_PASSWORD": "your-password",
        "STARROCKS_DATABASE": "your-database"
      }
    }
  }
}
```

## 可用工具

- `execute_query`: 执行SQL查询
- `execute_dml`: 执行数据操作
- `get_databases`: 获取数据库列表
- `get_tables`: 获取表列表
- `get_table_info`: 获取表结构信息