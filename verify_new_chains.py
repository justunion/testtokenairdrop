#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证新添加的测试链配置脚本
此脚本用于验证新添加的测试链配置是否正确保存
"""
import sys
import os
import json

# 将当前目录添加到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chain_config_manager import ChainConfigManager

def verify_new_chains():
    """验证新添加的测试链配置"""
    # 创建配置管理器实例
    config_manager = ChainConfigManager()
    
    # 显示配置文件路径
    print(f"配置文件路径: {config_manager.config_file}")
    
    # 获取所有测试链配置
    all_chains = config_manager.get_chains()
    print(f"\n总共有 {len(all_chains)} 个测试链配置")
    
    # 打印所有测试链的详细信息
    print(f"\n测试链详细信息:")
    for chain in all_chains:
        print(f"\n=== {chain['name']} ({chain['id']}) ===")
        print(f"  API URL: {chain['api_url']}")
        print(f"  代币名称: {chain['token_name']}")
        print(f"  描述: {chain.get('description', '无描述')}")
        
        # 打印领取策略
        print("  领取策略:")
        strategy = chain.get('claim_strategy', {})
        print(f"    单次领取数量: {strategy.get('amount', '未设置')}")
        print(f"    成功后间隔: {strategy.get('success_interval', '未设置')} 秒")
        print(f"    失败后重试: {strategy.get('retry_interval', '未设置')} 秒")
        print(f"    最大重试次数: {strategy.get('max_retries', '未设置')}")
        
        # 打印账号数量
        accounts = chain.get('accounts', [])
        print(f"  账号数量: {len(accounts)}")
    
    # 检查特定的新添加测试链是否存在
    new_chain_ids = ['bsc_testnet', 'berachain_bartio']
    print(f"\n验证新添加的测试链:")
    
    for chain_id in new_chain_ids:
        chain = config_manager.get_chain_by_id(chain_id)
        if chain:
            print(f"✓ {chain['name']} (ID: {chain_id}) 配置正确")
        else:
            print(f"✗ 未找到 {chain_id}")
    
    print(f"\n验证完成！请重新启动应用程序以查看所有测试链。")

if __name__ == "__main__":
    verify_new_chains()