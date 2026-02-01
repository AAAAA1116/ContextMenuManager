#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
打包脚本 - 将 GUI 程序打包成 EXE
"""

import PyInstaller.__main__
import os
import sys

def build_exe():
    """构建 EXE 文件"""
    print("=" * 50)
    print("开始打包右键菜单管理器为 EXE...")
    print("=" * 50)
    
    # PyInstaller 参数
    args = [
        "ContextMenuManagerGUI.py",  # 主程序文件
        "--name=ContextMenuManager",  # EXE 名称
        "--onefile",  # 打包成单个文件
        "--windowed",  # 无控制台窗口（GUI 模式）
        "--icon=NONE",  # 图标（如果有图标文件可以指定）
        "--clean",  # 清理临时文件
        "--noconfirm",  # 不确认覆盖
    ]
    
    # 如果有图标文件，取消注释下面这行并指定路径
    # args.append("--icon=icon.ico")
    
    try:
        PyInstaller.__main__.run(args)
        print("\n" + "=" * 50)
        print("打包完成！")
        print("EXE 文件位置: dist/ContextMenuManager.exe")
        print("=" * 50)
    except Exception as e:
        print(f"\n打包失败: {e}")
        print("\n请确保已安装 PyInstaller:")
        print("  pip install pyinstaller")
        sys.exit(1)


if __name__ == "__main__":
    build_exe()

