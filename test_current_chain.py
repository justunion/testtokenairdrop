#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试脚本：检查TokenClaimerApp中current_chain_id的初始化状态
"""

import sys
import os

# 添加项目路径
sys.path.append('d:/testtokenairdrop')

# 导入必要的模块
from chain_config_manager import ChainConfigManager

def test_current_chain_initialization():
    """测试current_chain_id的初始化状态"""
    
    # 创建配置管理器实例
    chain_manager = ChainConfigManager()
    
    # 获取所有测试链配置
    chains = chain_manager.get_chains()
    print("当前配置中的测试链:")
    for chain in chains:
        print(f"  - {chain['name']} (ID: {chain['id']})")
    
    # 检查current_chain_id是否在TokenClaimerApp类中定义
    from token_claimer_app import TokenClaimerApp
    
    # 检查类属性
    if hasattr(TokenClaimerApp, 'current_chain_id'):
        print("\ncurrent_chain_id 在类中定义为类属性")
    else:
        print("\ncurrent_chain_id 未在类中定义为类属性")
    
    # 检查实例属性（通过查看类定义）
    print("\n检查TokenClaimerApp类的__init__方法:")
    
    # 查看__init__方法源代码
    import inspect
    init_source = inspect.getsource(TokenClaimerApp.__init__)
    
    # 检查是否在__init__中初始化current_chain_id
    if 'current_chain_id' in init_source:
        print("current_chain_id 在__init__方法中有初始化")
        # 查找初始化行
        lines = init_source.split('\n')
        for i, line in enumerate(lines):
            if 'current_chain_id' in line:
                print(f"  第{i+1}行: {line.strip()}")
    else:
        print("current_chain_id 未在__init__方法中初始化")
        
    # 检查on_chain_selected方法
    on_chain_source = inspect.getsource(TokenClaimerApp.on_chain_selected)
    if 'current_chain_id' in on_chain_source:
        print("\ncurrent_chain_id 在on_chain_selected方法中有设置")
        lines = on_chain_source.split('\n')
        for i, line in enumerate(lines):
            if 'current_chain_id' in line and '=' in line:
                print(f"  第{i+1}行: {line.strip()}")
    else:
        print("\ncurrent_chain_id 未在on_chain_selected方法中设置")
        
    return app_instance

if __name__ == "__main__":
    print("=== 测试 current_chain_id 初始化状态 ===")
    test_current_chain_initialization()
    print("\n=== 测试完成 ===")