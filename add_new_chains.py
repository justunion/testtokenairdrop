#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加新的测试链配置脚本
此脚本用于向ChainConfigManager添加新的区块链测试网络配置
"""
import sys
import os

# 将当前目录添加到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chain_config_manager import ChainConfigManager

def add_new_chains():
    """添加新的测试链配置"""
    # 创建配置管理器实例
    config_manager = ChainConfigManager()
    
    # 定义要添加的新测试链
    new_chains = [
        {
            'id': 'bsc_testnet',
            'name': 'BSC Testnet',
            'api_url': 'https://data-seed-prebsc-1-s1.binance.org:8545',
            'token_name': 'BNB',
            'description': 'Binance Smart Chain测试网络',
            'claim_strategy': {
                'amount': 10,          # 单次领取数量
                'success_interval': 300,  # 领取成功后的间隔时间（秒）
                'retry_interval': 3600,    # 领取失败后的重试时间（秒）
                'max_retries': 3
            },
            'accounts': []
        },
        {
            'id': 'berachain_bartio',
            'name': 'Berachain Bartio',
            'api_url': 'https://bartio.rpc.berachain.com',
            'token_name': 'BERA',
            'description': 'Berachain Bartio测试网络',
            'claim_strategy': {
                'amount': 5,           # 单次领取数量
                'success_interval': 300,  # 领取成功后的间隔时间（秒）
                'retry_interval': 3600,    # 领取失败后的重试时间（秒）
                'max_retries': 3
            },
            'accounts': []
        }
    ]
    
    # 添加新测试链
    for chain in new_chains:
        print(f"\n尝试添加测试链: {chain['name']}")
        success, message = config_manager.add_chain(chain)
        if success:
            print(f"✓ 成功: {message}")
        else:
            print(f"✗ 失败: {message}")
    
    # 验证添加结果
    print(f"\n验证添加结果...")
    all_chains = config_manager.get_chains()
    print(f"当前共有 {len(all_chains)} 个测试链配置:")
    
    # 打印所有测试链名称和ID
    for chain in all_chains:
        print(f"- {chain['name']} (ID: {chain['id']})")
    
    print(f"\n提示: 请重新启动应用程序以查看新添加的测试链。")

if __name__ == "__main__":
    add_new_chains()