#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
查询目录结构工具
用法: python dir_tree.py [目标目录路径]
如果未指定路径，则默认查询当前工作目录。
"""

import os
import sys
from pathlib import Path

def list_directory_tree(path, prefix="", max_depth=None, current_depth=0, ignore_hidden=True):
    """
    递归打印目录树结构
    
    参数:
        path: 要遍历的目录路径 (str 或 Path)
        prefix: 每行输出的前缀（用于树形缩进）
        max_depth: 最大递归深度，None 表示无限制
        current_depth: 当前深度（内部使用）
        ignore_hidden: 是否忽略以点开头的隐藏文件/文件夹
    """
    # 处理 Path 对象
    path = Path(path)
    
    # 检查深度限制
    if max_depth is not None and current_depth > max_depth:
        return
    
    # 检查路径有效性
    if not path.exists():
        print(f"{prefix}[错误] 路径不存在: {path}")
        return
    if not path.is_dir():
        print(f"{prefix}[文件] {path.name}")
        return
    
    # 获取目录内容并排序（目录优先，然后文件）
    try:
        items = list(path.iterdir())
    except PermissionError:
        print(f"{prefix}[权限不足] {path.name}/")
        return
    
    # 过滤隐藏文件（如果需要）
    if ignore_hidden:
        items = [item for item in items if not item.name.startswith('.')]
    
    # 分类：目录和文件
    dirs = sorted([item for item in items if item.is_dir()], key=lambda x: x.name)
    files = sorted([item for item in items if item.is_file()], key=lambda x: x.name)
    
    # 合并列表，目录优先
    sorted_items = dirs + files
    
    # 遍历并打印
    for idx, item in enumerate(sorted_items):
        is_last = (idx == len(sorted_items) - 1)
        connector = "└── " if is_last else "├── "
        new_prefix = prefix + ("    " if is_last else "│   ")
        
        if item.is_dir():
            print(f"{prefix}{connector}{item.name}/")
            list_directory_tree(item, new_prefix, max_depth, current_depth + 1, ignore_hidden)
        else:
            # 获取文件大小（可选）
            try:
                size = item.stat().st_size
                size_str = f" ({format_size(size)})"
            except:
                size_str = ""
            print(f"{prefix}{connector}{item.name}{size_str}")

def format_size(size_bytes):
    """将字节数格式化为可读形式"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f}{unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f}TB"

def main():
    # 解析命令行参数
    if len(sys.argv) > 1:
        target_path = sys.argv[1]
    else:
        target_path = "."
    
    # 可选：深度限制参数（例如 python dir_tree.py /path 3）
    max_depth = None
    if len(sys.argv) > 2:
        try:
            max_depth = int(sys.argv[2])
        except ValueError:
            print("警告：深度参数必须是整数，将忽略深度限制。", file=sys.stderr)
    
    # 转换绝对路径并打印标题
    abs_path = Path(target_path).resolve()
    print(f"\n目录结构: {abs_path}")
    if max_depth is not None:
        print(f"(最大深度: {max_depth})")
    print()
    
    # 输出根目录
    print(abs_path.name if abs_path.name else abs_path)
    list_directory_tree(abs_path, max_depth=max_depth, ignore_hidden=True)

if __name__ == "__main__":
    main()