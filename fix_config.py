#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复测试链配置文件，确保包含所有默认测试链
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

print("修复测试链配置文件...")
print(f"当前配置文件路径: {config_file}")

# 定义所有默认测试链配置
default_chains = [
    {
        'id': 'solana_testnet',
        'name': 'Solana Testnet',
        'api_url': 'https://api.testnet.solana.com',
        'token_name': 'SOL',
        'description': 'Solana测试网络',
        'claim_strategy': {
            'amount': 10,          # 单次领取数量
            'success_interval': 300,  # 领取成功后的间隔时间（秒）
            'retry_interval': 3600     # 领取失败后的重试时间（秒）
        },
        'accounts': []
    },
    {
        'id': 'ethereum_sepolia',
        'name': 'Ethereum Sepolia',
        'api_url': 'https://sepolia.infura.io/v3/YOUR_PROJECT_ID',
        'token_name': 'ETH',
        'description': 'Ethereum Sepolia测试网络',
        'claim_strategy': {
            'amount': 1,           # 单次领取数量
            'success_interval': 300,  # 领取成功后的间隔时间（秒）
            'retry_interval': 3600     # 领取失败后的重试时间（秒）
        },
        'accounts': []
    },
    {
        'id': 'polygon_mumbai',
        'name': 'Polygon Mumbai',
        'api_url': 'https://rpc-mumbai.maticvigil.com',
        'token_name': 'MATIC',
        'description': 'Polygon Mumbai测试网络',
        'claim_strategy': {
            'amount': 10,          # 单次领取数量
            'success_interval': 300,  # 领取成功后的间隔时间（秒）
            'retry_interval': 3600     # 领取失败后的重试时间（秒）
        },
        'accounts': []
    },
    {
        'id': 'avalanche_fuji',
        'name': 'Avalanche Fuji',
        'api_url': 'https://api.avax-test.network/ext/bc/C/rpc',
        'token_name': 'AVAX',
        'description': 'Avalanche Fuji测试网络',
        'claim_strategy': {
            'amount': 2,           # 单次领取数量
            'success_interval': 300,  # 领取成功后的间隔时间（秒）
            'retry_interval': 3600     # 领取失败后的重试时间（秒）
        },
        'accounts': []
    }
]

# 读取当前配置
current_chains = []
if os.path.exists(config_file):
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            current_chains = json.load(f)
        print(f"当前配置中包含 {len(current_chains)} 个测试链")
    except Exception as e:
        print(f"读取当前配置文件失败: {e}")
        current_chains = []
else:
    current_chains = []
    print("配置文件不存在，将创建新的配置文件")

# 创建一个映射，用于快速查找当前配置中的测试链
current_chains_map = {chain['id']: chain for chain in current_chains}

# 合并配置：保留现有配置，添加缺失的默认配置
merged_chains = []
for default_chain in default_chains:
    chain_id = default_chain['id']
    if chain_id in current_chains_map:
        # 保留现有配置
        merged_chains.append(current_chains_map[chain_id])
        print(f"保留现有配置: {default_chain['name']}")
    else:
        # 添加缺失的默认配置
        merged_chains.append(default_chain)
        print(f"添加缺失的默认配置: {default_chain['name']}")

# 修复配置中的常见问题
for chain in merged_chains:
    # 修复Solana Testnet的API URL
    if chain.get('name') == 'Solana Testnet' and 'api_url' in chain:
        if chain['api_url'] == 'https://api.testnet.solana.comm':
            chain['api_url'] = 'https://api.testnet.solana.com'
            print('已修复Solana Testnet的API URL')
    
    # 确保retry_interval至少为3600秒（1小时）
    if 'claim_strategy' in chain:
        if 'retry_interval' not in chain['claim_strategy'] or chain['claim_strategy']['retry_interval'] < 3600:
            chain['claim_strategy']['retry_interval'] = 3600
            print(f'已修复{chain.get("name", "未知测试链")}的retry_interval为3600秒')
        
        # 确保success_interval至少为60秒（1分钟）
        if 'success_interval' not in chain['claim_strategy'] or chain['claim_strategy']['success_interval'] < 60:
            chain['claim_strategy']['success_interval'] = 60
            print(f'已修复{chain.get("name", "未知测试链")}的success_interval为60秒')
        
        # 确保max_retries至少为1次
        if 'max_retries' not in chain['claim_strategy']:
            chain['claim_strategy']['max_retries'] = 3
            print(f'已添加{chain.get("name", "未知测试链")}的max_retries为3次')
        elif not isinstance(chain['claim_strategy']['max_retries'], int) or chain['claim_strategy']['max_retries'] < 1:
            chain['claim_strategy']['max_retries'] = 3
            print(f'已修复{chain.get("name", "未知测试链")}的max_retries为3次')

# 确保配置目录存在
if not os.path.exists(config_dir):
    os.makedirs(config_dir)

# 保存修复后的配置
with open(config_file, 'w', encoding='utf-8') as f:
    json.dump(merged_chains, f, ensure_ascii=False, indent=4)

print(f'配置文件已成功修复并保存: {config_file}')
print(f'现在配置文件包含 {len(merged_chains)} 个测试链')
print('现在您可以重新启动应用程序，它应该会显示所有测试链。')