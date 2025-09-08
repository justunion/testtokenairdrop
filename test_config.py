#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试ChainConfigManager是否能正确返回所有默认测试链配置
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chain_config_manager import ChainConfigManager

# 初始化ChainConfigManager
config_manager = ChainConfigManager()

# 打印默认配置
print("默认配置中的测试链数量:", len(config_manager.default_chains))
print("默认测试链配置详情:")
for chain in config_manager.default_chains:
    print(f"- {chain['name']} (ID: {chain['id']})")
    print(f"  API URL: {chain['api_url']}")
    print(f"  Token Name: {chain['token_name']}")

# 获取所有测试链配置
chains = config_manager.get_chains()

print("\nget_chains()返回的测试链数量:", len(chains))
print("返回的测试链配置详情:")
for chain in chains:
    print(f"- {chain['name']} (ID: {chain['id']})")
    print(f"  API URL: {chain['api_url']}")
    print(f"  Token Name: {chain['token_name']}")

# 检查配置文件是否创建成功
print(f"\n配置文件路径: {config_manager.config_file}")
print(f"配置文件是否存在: {os.path.exists(config_manager.config_file)}")