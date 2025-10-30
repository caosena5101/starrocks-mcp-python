#!/usr/bin/env python3
"""
StarRocks MCP服务器测试脚本
用于验证服务器功能
"""

import os
import sys
import asyncio
import json

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.connection import db_connection


def test_database_connection():
    """测试数据库连接"""
    print("测试数据库连接...")
    try:
        if db_connection.test_connection():
            print("[OK] 数据库连接测试成功")
            return True
        else:
            print("[ERROR] 数据库连接测试失败")
            return False
    except Exception as e:
        print(f"[ERROR] 数据库连接测试异常: {e}")
        return False


def test_sql_query():
    """测试SQL查询功能"""
    print("\n测试SQL查询功能...")
    try:
        # 测试简单查询
        result = db_connection.execute_query("SELECT 1 as test_value")
        if result and result[0]['test_value'] == 1:
            print("[OK] SQL查询测试成功")
            return True
        else:
            print("[ERROR] SQL查询测试失败")
            return False
    except Exception as e:
        print(f"[ERROR] SQL查询测试异常: {e}")
        return False


def test_metadata_queries():
    """测试元数据查询功能"""
    print("\n测试元数据查询功能...")
    try:
        # 测试数据库列表查询
        databases = db_connection.execute_query("SHOW DATABASES")
        if databases:
            print(f"[OK] 数据库列表查询成功，找到 {len(databases)} 个数据库")
            
            # 测试表列表查询
            for db in databases[:3]:  # 只测试前3个数据库
                db_name = db['Database']
                try:
                    tables = db_connection.execute_query(f"SHOW TABLES FROM {db_name}")
                    if tables:
                        print(f"  - 数据库 {db_name}: {len(tables)} 个表")
                    else:
                        print(f"  - 数据库 {db_name}: 无表")
                except:
                    print(f"  - 数据库 {db_name}: 查询表失败")
            
            return True
        else:
            print("[ERROR] 数据库列表查询失败")
            return False
    except Exception as e:
        print(f"[ERROR] 元数据查询测试异常: {e}")
        return False


def test_dml_operations():
    """测试DML操作功能"""
    print("\n测试DML操作功能...")
    try:
        # 创建一个测试表（如果不存在）
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS test_mcp_server (
            id INT,
            name VARCHAR(50),
            created_time DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
        try:
            db_connection.execute_dml(create_table_sql)
            print("[OK] 测试表创建成功")
        except:
            print("[INFO] 测试表已存在或创建失败")
        
        # 测试插入数据
        insert_sql = "INSERT INTO test_mcp_server (id, name) VALUES (%s, %s)"
        affected_rows = db_connection.execute_dml(insert_sql, (1, "test_record"))
        if affected_rows > 0:
            print("[OK] 数据插入测试成功")
            
            # 测试查询插入的数据
            select_result = db_connection.execute_query("SELECT * FROM test_mcp_server WHERE id = 1")
            if select_result:
                print("[OK] 数据查询验证成功")
            else:
                print("[ERROR] 数据查询验证失败")
            
            # 测试删除数据
            delete_sql = "DELETE FROM test_mcp_server WHERE id = 1"
            deleted_rows = db_connection.execute_dml(delete_sql)
            if deleted_rows > 0:
                print("[OK] 数据删除测试成功")
            else:
                print("[ERROR] 数据删除测试失败")
            
            return True
        else:
            print("[ERROR] 数据插入测试失败")
            return False
            
    except Exception as e:
        print(f"[ERROR] DML操作测试异常: {e}")
        return False


async def main():
    """主测试函数"""
    print("StarRocks MCP服务器功能测试")
    print("=" * 50)
    
    # 运行所有测试
    tests = [
        test_database_connection,
        test_sql_query,
        test_metadata_queries,
        test_dml_operations
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_func in tests:
        if test_func():
            passed_tests += 1
    
    print("\n" + "=" * 50)
    print(f"测试结果: {passed_tests}/{total_tests} 通过")
    
    if passed_tests == total_tests:
        print("[SUCCESS] 所有测试通过！MCP服务器功能正常")
        return 0
    else:
        print("[WARNING] 部分测试失败，请检查配置和连接")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)