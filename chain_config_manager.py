# -*- coding: utf-8 -*-

"""
区块链测试链代币自动领取工具 - 测试链配置管理模块
"""

import json
import os
import platform


class ChainConfigManager:
    """测试链配置管理器，负责保存和加载测试链配置信息"""
    
    def __init__(self):
        """初始化测试链配置管理器"""
        # 确定配置文件路径
        self.config_file = self._get_config_file_path()
        
        # 默认测试链配置
        self.default_chains = [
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
    
    def _get_config_file_path(self):
        """获取配置文件的路径"""
        # 根据操作系统确定配置文件存放位置
        if platform.system() == 'Windows':
            app_data = os.environ.get('APPDATA')
            config_dir = os.path.join(app_data, 'TokenClaimer')
        else:
            # macOS 和 Linux 系统
            config_dir = os.path.join(os.path.expanduser('~'), '.token_claimer')
        
        # 确保配置目录存在
        if not os.path.exists(config_dir):
            os.makedirs(config_dir)
        
        # 返回配置文件的完整路径
        return os.path.join(config_dir, 'chain_config.json')
    
    def get_chains(self):
        """获取所有测试链配置"""
        try:
            # 检查配置文件是否存在
            if os.path.exists(self.config_file):
                # 读取配置文件
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    chains = json.load(f)
                    # 如果配置为空，返回默认配置
                    if not chains:
                        return self.default_chains.copy()
                    return chains
            else:
                # 如果配置文件不存在，保存默认配置并返回
                self.save_chains(self.default_chains)
                return self.default_chains.copy()
        except Exception as e:
            # 发生错误时，返回默认配置
            print(f'读取测试链配置文件时出错: {e}')
            return self.default_chains.copy()
    
    def save_chains(self, chains):
        """保存测试链配置"""
        try:
            # 保存配置到文件
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(chains, f, ensure_ascii=False, indent=4)
            
            return True
        except Exception as e:
            # 发生错误时，返回False
            print(f'保存测试链配置文件时出错: {e}')
            return False
    
    def add_chain(self, chain_config):
        """添加新的测试链配置"""
        # 验证配置
        is_valid, message = self._validate_chain_config(chain_config)
        if not is_valid:
            return False, message
        
        # 生成唯一ID
        if 'id' not in chain_config or not chain_config['id']:
            # 使用名称的小写形式作为ID
            chain_config['id'] = chain_config['name'].lower().replace(' ', '_')
        
        # 检查ID是否已存在
        chains = self.get_chains()
        for chain in chains:
            if chain['id'] == chain_config['id']:
                return False, '测试链ID已存在'
        
        # 添加新的测试链
        chains.append(chain_config)
        
        # 保存配置
        if self.save_chains(chains):
            return True, '添加成功'
        else:
            return False, '保存配置失败'
    
    def update_chain(self, chain_id, chain_config):
        """更新测试链配置"""
        # 验证配置
        is_valid, message = self._validate_chain_config(chain_config)
        if not is_valid:
            return False, message
        
        # 确保ID保持不变
        chain_config['id'] = chain_id
        
        # 获取所有测试链
        chains = self.get_chains()
        
        # 查找要更新的测试链
        for i, chain in enumerate(chains):
            if chain['id'] == chain_id:
                # 更新配置
                chains[i] = chain_config
                # 保存配置
                if self.save_chains(chains):
                    return True, '更新成功'
                else:
                    return False, '保存配置失败'
        
        return False, '未找到指定的测试链'
    
    def delete_chain(self, chain_id):
        """删除测试链配置"""
        # 不允许删除默认测试链
        if chain_id == 'solana_testnet':
            return False, '不允许删除默认测试链'
        
        # 获取所有测试链
        chains = self.get_chains()
        
        # 查找要删除的测试链
        for i, chain in enumerate(chains):
            if chain['id'] == chain_id:
                # 删除测试链
                chains.pop(i)
                # 保存配置
                if self.save_chains(chains):
                    return True, '删除成功'
                else:
                    return False, '保存配置失败'
        
        return False, '未找到指定的测试链'
    
    def _validate_chain_config(self, chain_config):
        """验证测试链配置是否有效"""
        # 检查必要的键是否存在
        required_keys = ['name', 'api_url', 'token_name']
        for key in required_keys:
            if key not in chain_config or not chain_config[key].strip():
                return False, f'缺少必要的配置项: {key}'
        
        # 验证API URL格式（简单验证）
        if not chain_config['api_url'].startswith(('http://', 'https://')):
            return False, 'API地址格式不正确，必须以http://或https://开头'
        
        # 验证测试链名称（不能包含特殊字符）
        if not all(c.isalnum() or c in ' -_' for c in chain_config['name']):
            return False, '测试链名称只能包含字母、数字、空格、连字符和下划线'
        
        # 验证代币名称（不能包含特殊字符）
        if not all(c.isalnum() or c in ' -_' for c in chain_config['token_name']):
            return False, '代币名称只能包含字母、数字、空格、连字符和下划线'
        
        # 初始化或更新领取策略，确保使用正确的默认值
        if 'claim_strategy' not in chain_config:
            chain_config['claim_strategy'] = {
                'amount': 10,
                'success_interval': 300,
                'retry_interval': 3600,
                'max_retries': 3  # 默认重试次数为3次
            }
        else:
            # 确保字段存在且类型正确，但不限制最小值，允许用户自定义设置
            if 'retry_interval' not in chain_config['claim_strategy'] or not isinstance(chain_config['claim_strategy']['retry_interval'], int):
                chain_config['claim_strategy']['retry_interval'] = 3600
            if 'success_interval' not in chain_config['claim_strategy'] or not isinstance(chain_config['claim_strategy']['success_interval'], int):
                chain_config['claim_strategy']['success_interval'] = 300
            # 确保max_retries至少为1次
            if 'max_retries' not in chain_config['claim_strategy'] or not isinstance(chain_config['claim_strategy']['max_retries'], int) or chain_config['claim_strategy']['max_retries'] < 1:
                chain_config['claim_strategy']['max_retries'] = 3
        
        # 初始化账号列表（如果不存在）
        if 'accounts' not in chain_config:
            chain_config['accounts'] = []
        
        return True, '配置有效'
    
    def reset_chains(self):
        """重置测试链配置为默认值"""
        return self.save_chains(self.default_chains)
    
    def get_chain_by_id(self, chain_id):
        """根据ID获取测试链配置"""
        chains = self.get_chains()
        for chain in chains:
            if chain['id'] == chain_id:
                return chain
        return None
    
    def add_account(self, chain_id, account_config):
        """添加账号到测试链"""
        # 验证账号配置
        is_valid, message = self._validate_account(account_config)
        if not is_valid:
            return False, message
        
        # 获取测试链配置
        chains = self.get_chains()
        for i, chain in enumerate(chains):
            if chain['id'] == chain_id:
                # 确保accounts字段已初始化
                if 'accounts' not in chain:
                    chain['accounts'] = []
                
                # 检查账号是否已存在
                for account in chain['accounts']:
                    if account['public_key'] == account_config['public_key']:
                        return False, '账号已存在'
                
                # 添加账号
                chain['accounts'].append(account_config)
                
                # 保存配置
                if self.save_chains(chains):
                    return True, '添加成功'
                else:
                    return False, '保存配置失败'
        
        return False, '未找到指定的测试链'
    
    def update_account(self, chain_id, old_public_key, account_config):
        """更新测试链中的账号"""
        # 验证账号配置
        is_valid, message = self._validate_account(account_config)
        if not is_valid:
            return False, message
        
        # 获取测试链配置
        chains = self.get_chains()
        for i, chain in enumerate(chains):
            if chain['id'] == chain_id:
                # 确保accounts字段已初始化
                if 'accounts' not in chain:
                    chain['accounts'] = []
                
                # 查找账号
                for j, account in enumerate(chain['accounts']):
                    if account['public_key'] == old_public_key:
                        # 检查新的公钥是否与其他账号冲突
                        if account_config['public_key'] != old_public_key:
                            for acc in chain['accounts']:
                                if acc['public_key'] == account_config['public_key']:
                                    return False, '新公钥已存在'
                        
                        # 更新账号
                        chain['accounts'][j] = account_config
                        
                        # 保存配置
                        if self.save_chains(chains):
                            return True, '更新成功'
                        else:
                            return False, '保存配置失败'
                
                return False, '未找到指定的账号'
        
        return False, '未找到指定的测试链'
    
    def delete_account(self, chain_id, public_key):
        """从测试链中删除账号"""
        # 获取测试链配置
        chains = self.get_chains()
        for i, chain in enumerate(chains):
            if chain['id'] == chain_id:
                # 确保accounts字段已初始化
                if 'accounts' not in chain:
                    chain['accounts'] = []
                
                # 查找账号
                for j, account in enumerate(chain['accounts']):
                    if account['public_key'] == public_key:
                        # 删除账号
                        chain['accounts'].pop(j)
                        
                        # 保存配置
                        if self.save_chains(chains):
                            return True, '删除成功'
                        else:
                            return False, '保存配置失败'
                
                return False, '未找到指定的账号'
        
        return False, '未找到指定的测试链'
    
    def _validate_account(self, account_config):
        """验证账号配置是否有效"""
        # 检查必要的键是否存在
        if 'public_key' not in account_config or not account_config['public_key'].strip():
            return False, '公钥地址不能为空'
        
        # 如果有名称，验证名称格式
        if 'name' in account_config and account_config['name']:
            if not all(c.isalnum() or c in ' -_' for c in account_config['name']):
                return False, '账号名称只能包含字母、数字、空格、连字符和下划线'
        else:
            # 如果没有名称，使用公钥的前8个字符作为名称
            account_config['name'] = account_config['public_key'][:8]
        
        # 确保余额字段存在（将在运行时更新）
        if 'balance' not in account_config:
            account_config['balance'] = 0.0
        
        return True, '配置有效'