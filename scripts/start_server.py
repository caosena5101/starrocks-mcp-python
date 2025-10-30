#!/usr/bin/env python3
"""
StarRocks MCP服务器启动脚本
用于测试和开发环境
"""

import os
import sys
import subprocess
import argparse

def main():
    parser = argparse.ArgumentParser(description='启动StarRocks MCP服务器')
    parser.add_argument('--env-file', help='环境变量文件路径', default='.env')
    parser.add_argument('--debug', action='store_true', help='启用调试模式')
    
    args = parser.parse_args()
    
    # 检查环境变量文件
    if os.path.exists(args.env_file):
        print(f"使用环境变量文件: {args.env_file}")
    else:
        print(f"警告: 环境变量文件 {args.env_file} 不存在")
        print("请确保已设置以下环境变量:")
        print("  - STARROCKS_HOST")
        print("  - STARROCKS_PORT") 
        print("  - STARROCKS_USER")
        print("  - STARROCKS_PASSWORD")
        print("  - STARROCKS_DATABASE (可选)")
    
    # 构建启动命令
    cmd = [sys.executable, "src/main.py"]
    
    if args.debug:
        print("调试模式已启用")
        cmd.insert(1, "-u")  # 无缓冲输出
    
    print("启动StarRocks MCP服务器...")
    print(f"命令: {' '.join(cmd)}")
    print("按 Ctrl+C 停止服务器")
    
    try:
        # 获取项目根目录（脚本所在目录的父目录）
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        subprocess.run(cmd, cwd=project_root)
    except KeyboardInterrupt:
        print("\n服务器已停止")
    except Exception as e:
        print(f"启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()