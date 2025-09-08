# -*- coding: utf-8 -*-

"""
配置清理工具 - 用于删除废弃的配置项
"""

import json
import os
import sys

# 配置文件路径
CONFIG_PATH = os.path.join(os.environ.get('APPDATA', ''), 'TokenClaimer', 'chain_config.json')

# 定义有效的配置字段
VALID_CHAIN_FIELDS = {
    'name', 'api_url', 'token_name', 'description', 'claim_strategy', 'accounts', 'id'
}

VALID_CLAIM_STRATEGY_FIELDS = {
    'amount', 'success_interval', 'retry_interval'
}

VALID_ACCOUNT_FIELDS = {
    'public_key', 'name', 'balance', 'status'
}

def load_config():
    """加载配置文件"""
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f'错误: 找不到配置文件 {CONFIG_PATH}')
        return []
    except json.JSONDecodeError:
        print(f'错误: 配置文件 {CONFIG_PATH} 格式无效')
        return []

def clean_config(config):
    """清理配置文件中的废弃字段"""
    cleaned_config = []
    cleaned_count = 0
    
    for chain in config:
        # 移除废弃的测试链配置字段
        cleaned_chain = {k: v for k, v in chain.items() if k in VALID_CHAIN_FIELDS}
        
        # 清理claim_strategy
        if 'claim_strategy' in cleaned_chain and cleaned_chain['claim_strategy']:
            cleaned_chain['claim_strategy'] = {
                k: v for k, v in cleaned_chain['claim_strategy'].items() 
                if k in VALID_CLAIM_STRATEGY_FIELDS
            }
        
        # 清理accounts
        if 'accounts' in cleaned_chain and isinstance(cleaned_chain['accounts'], list):
            cleaned_accounts = []
            for account in cleaned_chain['accounts']:
                cleaned_account = {k: v for k, v in account.items() if k in VALID_ACCOUNT_FIELDS}
                # 确保账号信息完整
                if 'public_key' in cleaned_account and cleaned_account['public_key']:
                    cleaned_accounts.append(cleaned_account)
            cleaned_chain['accounts'] = cleaned_accounts
        
        # 检查测试链配置是否有效
        if 'id' in cleaned_chain and 'name' in cleaned_chain:
            cleaned_config.append(cleaned_chain)
            if len(chain) != len(cleaned_chain):
                cleaned_count += 1
    
    return cleaned_config, cleaned_count

def save_config(config):
    """保存清理后的配置文件"""
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
        
        with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f'保存配置文件失败: {str(e)}')
        return False

def main():
    """主函数"""
    print(f'开始清理配置文件: {CONFIG_PATH}')
    
    # 加载配置
    config = load_config()
    if not config:
        print('没有配置需要清理')
        return
    
    # 清理配置
    cleaned_config, cleaned_count = clean_config(config)
    
    # 保存清理后的配置
    if save_config(cleaned_config):
        print(f'配置文件清理完成！共清理了 {cleaned_count} 个测试链的废弃配置项')
        print(f'清理后的测试链数量: {len(cleaned_config)}')
    else:
        print('配置文件清理失败')

if __name__ == '__main__':
    main()