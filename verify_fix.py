#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证修复后的测试链配置文件是否包含所有测试链
"""

import os
import json

# 获取配置文件路径
if os.name == 'nt':  # Windows系统
    app_data = os.environ.get('APPDATA')
    config_dir = os.path.join(app_data, 'TokenClaimer')
else:  # macOS 和 Linux 系统
    config_dir = os.path.join(os.path.expanduser('~'), '.token_claimer')

config_file = os.path.join(config_dir, 'chain_config.json')

print("验证修复后的配置文件...")
print(f"配置文件路径: {config_file}")

# 检查配置文件是否存在
if not os.path.exists(config_file):
    print("错误: 配置文件不存在")
    exit(1)

# 读取配置文件
with open(config_file, 'r', encoding='utf-8') as f:
    chains = json.load(f)

print(f"配置文件中包含 {len(chains)} 个测试链:")
for chain in chains:
    print(f"- {chain['name']} (ID: {chain['id']})")
    print(f"  API URL: {chain['api_url']}")
    print(f"  Token Name: {chain['token_name']}")
    print(f"  Claim Strategy: {chain.get('claim_strategy', '无')}")
    print(f"  账号数量: {len(chain.get('accounts', []))}")
    print()

# 验证所有预期的测试链是否存在
expected_chains = ['solana_testnet', 'ethereum_sepolia', 'polygon_mumbai', 'avalanche_fuji']
missing_chains = []
for chain_id in expected_chains:
    found = False
    for chain in chains:
        if chain['id'] == chain_id:
            found = True
            break
    if not found:
        missing_chains.append(chain_id)

if missing_chains:
    print(f"错误: 缺少以下测试链: {', '.join(missing_chains)}")
else:
    print("成功: 所有预期的测试链都已包含在配置文件中!")
    print("\n现在您可以重新启动应用程序，它应该会显示所有测试链。")