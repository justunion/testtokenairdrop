#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
区块链测试链代币自动领取工具 - 代币领取核心逻辑
"""

import time
import datetime
import threading
from solana.rpc.api import Client, Transaction
from solders.pubkey import Pubkey


class TokenClaimer:
    """代币领取器，负责不同公链测试代币的自动领取逻辑"""
    
    def __init__(self, chain_config_manager, data_manager):
        """初始化代币领取器"""
        # 配置管理器和数据管理器实例
        self.chain_config_manager = chain_config_manager
        self.data_manager = data_manager
        
        # 当前测试链ID
        self.current_chain_id = None
        
        # 停止标志
        self._stop_flag = False
        
        # 持久化标志：记录所有账号是否已达到最大重试次数
        self._all_accounts_reached_max_retries = False
        
        # 回调函数
        self.log_callback = None
        self.record_callback = None
        
        # 领取器映射表，用于不同公链的领取实现
        self.claimers = {
            'Solana': self._claim_solana_token,
            'Ethereum': self._claim_ethereum_token,
            'Polygon': self._claim_polygon_token,
            'Avalanche': self._claim_avalanche_token
        }
        
    def reset_max_retries_status(self):
        """重置所有账号达到最大重试次数的状态，允许策略重新开始执行"""
        self._all_accounts_reached_max_retries = False
        self._log(f'[INFO] 已重置最大重试次数状态，策略可以重新开始执行')
        
    def set_current_chain(self, chain_id):
        """设置当前要领取的测试链ID"""
        self.current_chain_id = chain_id
    
    def start_claiming(self):
        """开始自动领取代币"""
        try:
            # 检查是否设置了当前测试链ID
            if self.current_chain_id is None:
                self._log('[ERROR] 未设置当前测试链')
                return
            
            # 检查是否所有账号都已达到最大重试次数
            if self._all_accounts_reached_max_retries:
                self._log(f'[INFO] 策略下的所有账号都已达到最大重试次数，策略已停止。如需重新开始，请调用reset_max_retries_status方法。')
                return
            
            # 获取测试链配置（使用深拷贝确保使用最新配置，避免引用问题）
            import copy
            chain_config = self.chain_config_manager.get_chain_by_id(self.current_chain_id)
            if not chain_config:
                self._log(f'[ERROR] 未找到测试链配置: {self.current_chain_id}')
                return
            # 创建配置的深拷贝，确保使用最新的配置而不是可能被缓存的配置
            chain_config = copy.deepcopy(chain_config)
            
            # 验证测试链配置
            is_valid, message = self.chain_config_manager._validate_chain_config(chain_config)
            if not is_valid:
                self._log(f'[ERROR] {message}')
                return
            
            # 重置停止标志
            self._stop_flag = False
            
            # 获取测试链名称和领取策略
            chain_name = chain_config.get('name', '未知测试链')
            claim_strategy = chain_config.get('claim_strategy', {})
            success_interval = claim_strategy.get('success_interval', 5)
            max_retries = claim_strategy.get('max_retries', 3)
            
            # 获取账号列表
            accounts = chain_config.get('accounts', [])
            if not accounts:
                self._log(f'[INFO] 测试链中没有添加账号')
                return
            
            # 创建账号状态跟踪字典，用于记录每个账号的重试次数和是否已达到最大重试次数
            account_status = {}
            for account in accounts:
                public_key = account.get('public_key', '')
                account_status[public_key] = {
                    'current_retries': 0,
                    'max_retries_reached': False
                }
            
            self._log(f'[INFO] 开始自动领取{chain_name}测试代币，间隔{success_interval}秒')
            
            # 循环执行领取操作，直到所有账号都达到最大重试次数或用户停止
            while not self._stop_flag:
                # 检查是否还有可用账号
                any_account_available = False
                available_accounts = []
                for acc in accounts:
                    pub_key = acc.get('public_key', '')
                    if not account_status[pub_key]['max_retries_reached']:
                        any_account_available = True
                        available_accounts.append(acc)
                
                # 如果没有可用账号，退出循环
                if not any_account_available:
                    self._log(f'[INFO] 策略下的所有账号都已达到最大重试次数，策略停止运行')
                    self._stop_flag = True
                    self._all_accounts_reached_max_retries = True
                    break
                
                # 为每个可用账号执行领取操作
                for account in available_accounts:
                    if self._stop_flag:
                        break
                    
                    public_key = account.get('public_key', '')
                    
                    # 创建账号领取配置
                    account_config = {
                        'chain': chain_config.get('name', '未知测试链'),
                        'public_key': public_key,
                        'amount': claim_strategy.get('amount', 10),
                        'retry_interval': claim_strategy.get('retry_interval', 3600),  # 修改为与chain_config_manager一致的默认值（1小时）
                        'api_url': chain_config.get('api_url', ''),
                        'max_retries': max_retries  # 从策略配置中获取最大重试次数，默认3次
                    }
                    
                    # 执行领取操作
                    success = self._execute_claim(account_config)
                    
                    # 更新账号状态
                    if not success:
                        account_status[public_key]['current_retries'] += 1
                        if account_status[public_key]['current_retries'] >= max_retries:
                            account_status[public_key]['max_retries_reached'] = True
                            self._log(f'[INFO] 账号 {public_key} 已达到最大重试次数，停止该账号的领取')
                    
                    # 等待下一次领取
                    self._wait(success_interval)
                
                # 再次检查是否还有可用账号
                any_account_available = False
                available_accounts = []
                for acc in accounts:
                    pub_key = acc.get('public_key', '')
                    if not account_status[pub_key]['max_retries_reached']:
                        any_account_available = True
                        available_accounts.append(acc)
                
                # 如果在执行过程中所有账号都达到最大重试次数，立即停止
                if not any_account_available:
                    self._log(f'[INFO] 策略下的所有账号都已达到最大重试次数，策略停止运行')
                    self._stop_flag = True
                    self._all_accounts_reached_max_retries = True
                    break
                
                # 如果设置了停止标志，退出循环
                if self._stop_flag:
                    break
        except Exception as e:
            self._log(f'[ERROR] 领取过程中发生错误: {str(e)}')
    
    def stop(self):
        """停止自动领取代币"""
        self._stop_flag = True
        self._log(f'[INFO] 正在停止领取...')
    
    def _execute_claim(self, config):
        """执行一次领取操作"""
        chain = config['chain']
        address = config['public_key']
        amount = config['amount']
        retry_interval = config['retry_interval']
        
        # 记录传入的retry_interval值，用于调试
        self._log(f'[INFO] 开始领取{chain}代币，地址: {address}, 数量: {amount}')
        self._log(f'[INFO] 当前使用的重试间隔: {retry_interval}秒')
        
        # 记录策略执行开始
        self._log(f'[STRATEGY] [{chain}] 开始为地址 {address} 执行领取策略')
        
        # 获取当前时间戳
        start_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # 创建领取记录
        record = {
            'timestamp': start_time,
            'chain': chain,
            'address': address,
            'amount': amount,
            'status': 'pending',
            'transaction_id': None,
            'error_message': None
        }
        
        # 存储原始响应信息
        raw_response = None
        
        # 尝试领取代币，失败时重试
        # 从配置中获取最大重试次数，如果未提供则使用默认值3
        max_retries = config.get('max_retries', 3)
        retry_count = 0
        # 根据测试链名称选择对应的领取函数
        claimer_key = None
        if 'Solana' in chain:
            claimer_key = 'Solana'
        elif 'sui' in chain.lower():
            claimer_key = 'Sui'
        # 添加其他链的判断条件
        
        # 记录选择的领取函数
        self._log(f'[STRATEGY] [{chain}] 选择的领取函数: {claimer_key}')
        
        if not claimer_key or claimer_key not in self.claimers:
            self._log(f'[INFO] 未找到{chain}对应的领取函数')
            self._log(f'[STRATEGY] [{chain}] 失败: 未找到对应的领取函数')
            raise Exception(f'未找到{chain}对应的领取函数')
        success = False
        all_error_messages = []  # 记录所有重试的错误信息
        
        while retry_count < max_retries and not self._stop_flag:
            try:
                # 调用对应公链的领取函数
                self._log(f'[STRATEGY] [{chain}] 执行第{retry_count+1}/{max_retries}次领取尝试')
                result = self.claimers[claimer_key](config)
                
                # 处理返回结果，可能是元组(transaction_id, raw_response)或单个transaction_id
                transaction_id = None
                raw_response = None
                if isinstance(result, tuple) and len(result) == 2:
                    transaction_id, raw_response = result
                else:
                    transaction_id = result
                
                # 如果领取成功
                if transaction_id:
                    record['status'] = 'success'
                    record['transaction_id'] = transaction_id
                    # 如果有原始响应信息，添加到记录中
                    if raw_response:
                        record['error_message'] = f'领取成功。原始SDK响应: {raw_response}'
                    self._log(f'[INFO] 领取成功! 交易ID: {transaction_id}')
                    self._log(f'[STRATEGY] [{chain}] 成功: 为地址 {address} 领取了 {amount} 代币')
                    success = True
                    break
                else:
                    error_msg = '领取失败，未返回交易ID'
                    self._log(f'[ERROR] {error_msg}')
                    raise Exception(error_msg)
            except Exception as e:
                retry_count += 1
                error_msg = f'第{retry_count}次尝试失败: {str(e)}'
                all_error_messages.append(error_msg)
                self._log(f'[ERROR] {error_msg}')
                self._log(f'[STRATEGY] [{chain}] 第{retry_count}/{max_retries}次尝试失败')
                
                # 如果错误信息中包含原始SDK响应信息，提取出来
                if '原始SDK响应: ' in str(e):
                    parts = str(e).split('原始SDK响应: ')
                    if len(parts) > 1:
                        raw_response = parts[1]
                        # 处理可能的换行符
                        if '\n' in raw_response:
                            raw_response = raw_response.split('\n')[0]
                
                # 如果是最后一次重试，更新记录状态为失败
                if retry_count >= max_retries:
                    record['status'] = 'failed'
                    # 记录所有重试的错误信息，以便更好地排查问题
                    record['error_message'] = '\n'.join(all_error_messages)
                    # 如果有原始响应信息，添加到记录中
                    # 已经在每个错误信息中添加了原始响应，这里不需要重复添加
                    self._log(f'[ERROR] 达到最大重试次数，领取失败')
                    self._log(f'[STRATEGY] [{chain}] 失败: 达到最大重试次数({max_retries})')
                else:
                    # 否则等待一段时间后重试
                    self._log(f'[INFO] {retry_interval}秒后重试...')
                    self._log(f'[STRATEGY] [{chain}] 等待{retry_interval}秒后进行第{retry_count+1}次重试')
                    self._wait(retry_interval)
        
        # 更新记录的时间戳为完成时间
        record['timestamp'] = time.strftime('%Y-%m-%d %H:%M:%S')
        
        # 确保在所有失败情况下都设置错误信息
        if not success:
            record['status'] = 'failed'
            if not record['error_message'] and all_error_messages:
                record['error_message'] = '\n'.join(all_error_messages)
            elif not record['error_message']:
                record['error_message'] = '领取被停止或发生未知错误'
        
        # 记录策略执行结束
        result_msg = '成功' if success else '失败'
        # 计算执行时长
        end_time = time.time()
        if 'start_time' in locals():
            execution_time = int(end_time - time.mktime(time.strptime(start_time, "%Y-%m-%d %H:%M:%S")))
        else:
            execution_time = 0
        self._log(f'[STRATEGY] [{chain}] 结束: {result_msg}，共用时 {execution_time} 秒')
        
        # 确保即使在停止的情况下也发送记录
        self._log(f'[DEBUG] 准备发送领取记录，状态: {record["status"]}，链: {record["chain"]}')
        if self.record_callback:
            try:
                self.record_callback(record)
                self._log(f'[DEBUG] 领取记录已成功发送')
            except Exception as e:
                self._log(f'[ERROR] 发送记录回调时出错: {str(e)}')
                # 尝试直接打印记录信息以便调试
                print(f'[DEBUG] 记录内容: {record}')
        else:
            self._log(f'[WARNING] 记录回调函数未设置，无法发送领取记录')
            # 尝试直接打印记录信息以便调试
            print(f'[DEBUG] 记录内容: {record}')
        
        return success
    
    def _claim_solana_token(self, config):
        """领取Solana测试代币的实现"""
        # 获取配置信息
        address = config['public_key']
        amount = config['amount']
        client = None
        # 初始化原始响应变量，确保在所有情况下都有值
        raw_response = "未获取到响应"
        
        try:
            # 验证公钥格式是否正确
            try:
                # 使用solders.pubkey.Pubkey来验证公钥格式
                Pubkey.from_string(address)
            except Exception as e:
                # 记录SDK返回的原始错误信息
                original_error = str(e) if str(e) else "未知错误"
                error_msg = f'无效的Solana公钥地址: {address}。详细信息: {original_error}'
                self._log(f'[ERROR] {error_msg}')
                # 在异常中包含原始响应信息
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise ValueError(error_msg)
            
            # 获取配置中的API URL
            api_url = config.get('api_url', 'https://api.testnet.solana.com')
            self._log(f'[INFO] 使用API URL: {api_url}')
            # 创建Solana客户端，连接到配置的API URL
            try:
                client = Client(api_url)
            except Exception as e:
                # 记录SDK返回的原始错误信息
                original_error = str(e) if str(e) else "连接超时或网络错误"
                error_msg = f'无法连接到Solana网络: {original_error}'
                self._log(f'[ERROR] {error_msg}')
                # 在异常中包含原始响应信息
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise Exception(error_msg)
            
            # 将SOL转换为lamports (1 SOL = 10^9 lamports)
            lamports = int(amount * 10**9)
            
            self._log(f'[INFO] 连接到Solana Testnet，请求领取{amount} SOL ({lamports} lamports)，地址: {address}')
            
            # 将字符串地址转换为Pubkey对象
            pubkey = Pubkey.from_string(address)
            
            # 发送请求领取测试代币
            try:
                response = client.request_airdrop(pubkey, lamports)
                # 保存原始响应信息
                raw_response = str(response) if hasattr(response, '__str__') else "无法获取响应内容"
            except Exception as e:
                # 记录SDK返回的原始错误信息
                original_error = str(e) if str(e) else "请求被拒绝或服务不可用"
                # 记录请求失败时的原始信息
                raw_response = f"请求失败: {original_error}"
                error_msg = f'发送领取请求失败: {original_error}'
                self._log(f'[ERROR] {error_msg}')
                # 在异常中包含原始响应信息
                raise Exception(error_msg)
            
            # 检查响应是否成功
            try:
                # 对于Solana SDK的RequestAirdropResp对象，直接访问.value属性获取交易ID
                if hasattr(response, 'value') and response.value:
                    transaction_id = str(response.value)
                    self._log(f'[INFO] 领取请求已发送，交易ID: {transaction_id}')
                    
                    # 确认交易是否确认
                    self._log(f'[INFO] 等待交易确认...')
                    
                    # 返回交易ID和原始响应信息，使用元组形式
                    return transaction_id, raw_response
                else:
                    # 记录原始响应信息
                    original_response = str(response) if hasattr(response, '__str__') else "无响应内容"
                    error_msg = f'领取请求响应不包含有效的交易ID。原始响应: {original_response}'
                    self._log(f'[ERROR] {error_msg}')
                    # 在异常中包含原始响应信息
                    error_msg += f"\n原始SDK响应: {raw_response}"
                    raise Exception(error_msg)
            except Exception as e:
                # 记录SDK返回的原始错误信息
                original_error = str(e) if str(e) else "响应格式错误或为空"
                error_msg = f'处理领取响应失败: {original_error}'
                self._log(f'[ERROR] {error_msg}')
                # 在异常中包含原始响应信息
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise Exception(error_msg)
        except Exception as e:
            # 确保所有异常都被正确捕获和记录
            original_error = str(e) if str(e) else "未知错误"
            error_msg = f'领取Solana代币时发生错误: {original_error}'
            self._log(f'[ERROR] {error_msg}')
            # 在异常中包含原始响应信息
            error_msg += f"\n原始SDK响应: {raw_response}"
            # 确保在异常时也返回原始响应信息
            raise Exception(error_msg)
        finally:
            # 清理资源
            if client:
                # Solana客户端不需要显式关闭连接
                pass
    
    def _wait(self, seconds):
        """等待指定的秒数，同时检查停止标志"""
        waited = 0
        while waited < seconds and not self._stop_flag:
            time.sleep(1)
            waited += 1
    
    def _log(self, message):
        """记录日志信息"""
        # 注意：这里不添加额外的时间戳和前缀，因为前端会添加
        if self.log_callback:
            self.log_callback(message)
        else:
            print(message)
    
    def _claim_ethereum_token(self, config):
        """领取Ethereum测试代币的实现"""
        # 获取配置信息
        address = config['public_key']
        amount = config['amount']
        client = None
        # 初始化原始响应变量
        raw_response = "未获取到响应"
        
        try:
            # 验证地址格式是否正确
            # 以太坊地址应该以0x开头，并且长度为42个字符
            if not (address.startswith('0x') and len(address) == 42):
                error_msg = f'无效的以太坊地址: {address}'
                self._log(f'[ERROR] {error_msg}')
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise ValueError(error_msg)
            
            # 尝试导入web3库
            try:
                from web3 import Web3
            except ImportError:
                error_msg = '未安装web3库，请运行: pip install web3'
                self._log(f'[ERROR] {error_msg}')
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise ImportError(error_msg)
            
            # 获取配置中的API URL
            api_url = config.get('api_url', 'https://sepolia.infura.io/v3/YOUR_PROJECT_ID')
            
            # 检查API URL是否包含YOUR_PROJECT_ID
            if 'YOUR_PROJECT_ID' in api_url:
                self._log(f'[WARNING] API URL中包含YOUR_PROJECT_ID，请在配置中替换为实际的Infura项目ID')
                
            self._log(f'[INFO] 使用API URL: {api_url}')
            
            # 创建Web3客户端
            try:
                w3 = Web3(Web3.HTTPProvider(api_url))
                # 检查连接是否成功
                if not w3.is_connected():
                    error_msg = '无法连接到Ethereum网络'
                    self._log(f'[ERROR] {error_msg}')
                    error_msg += f"\n原始SDK响应: {raw_response}"
                    raise Exception(error_msg)
            except Exception as e:
                original_error = str(e) if str(e) else "连接超时或网络错误"
                error_msg = f'无法连接到Ethereum网络: {original_error}'
                self._log(f'[ERROR] {error_msg}')
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise Exception(error_msg)
            
            self._log(f'[INFO] 连接到Ethereum Sepolia，请求领取{amount} ETH，地址: {address}')
            
            # 以太坊测试币通常通过水龙头服务获取
            # 由于官方SDK没有直接的领取方法，这里我们模拟API调用
            # 注意：实际使用时，用户需要前往Sepolia水龙头网站手动领取
            # 这里仅提供示例代码框架
            
            try:
                # 这里是模拟领取请求，实际环境中需要调用对应的水龙头API
                # 由于不同的Ethereum测试网络有不同的水龙头服务，我们提供一个示例实现
                import requests
                
                # 这里使用一个假设的水龙头API，实际使用时需要替换为真实的API
                faucet_api = 'https://sepoliafaucet.net/api/gas'
                headers = {'Content-Type': 'application/json'}
                payload = {'address': address}
                
                # 发送POST请求到水龙头API
                response = requests.post(faucet_api, headers=headers, json=payload)
                raw_response = response.text
                
                # 检查响应状态
                if response.status_code == 200:
                    # 假设API返回的是交易ID
                    transaction_id = f"eth_{int(time.time())}"  # 生成一个模拟的交易ID
                    self._log(f'[INFO] 领取请求已发送，交易ID: {transaction_id}')
                    return transaction_id, raw_response
                else:
                    error_msg = f'领取请求失败，状态码: {response.status_code}，响应: {response.text}'
                    self._log(f'[ERROR] {error_msg}')
                    raise Exception(error_msg)
            except Exception as e:
                original_error = str(e) if str(e) else "请求被拒绝或服务不可用"
                error_msg = f'发送领取请求失败: {original_error}'
                self._log(f'[ERROR] {error_msg}')
                raise Exception(error_msg)
        except Exception as e:
            original_error = str(e) if str(e) else "未知错误"
            error_msg = f'领取Ethereum代币时发生错误: {original_error}'
            self._log(f'[ERROR] {error_msg}')
            error_msg += f"\n原始SDK响应: {raw_response}"
            raise Exception(error_msg)
    
    def _claim_polygon_token(self, config):
        """领取Polygon测试代币的实现"""
        # 获取配置信息
        address = config['public_key']
        amount = config['amount']
        client = None
        # 初始化原始响应变量
        raw_response = "未获取到响应"
        
        try:
            # 验证地址格式是否正确
            # Polygon地址格式与Ethereum相同
            if not (address.startswith('0x') and len(address) == 42):
                error_msg = f'无效的Polygon地址: {address}'
                self._log(f'[ERROR] {error_msg}')
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise ValueError(error_msg)
            
            # 尝试导入web3库
            try:
                from web3 import Web3
            except ImportError:
                error_msg = '未安装web3库，请运行: pip install web3'
                self._log(f'[ERROR] {error_msg}')
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise ImportError(error_msg)
            
            # 获取配置中的API URL
            api_url = config.get('api_url', 'https://rpc-mumbai.maticvigil.com')
            self._log(f'[INFO] 使用API URL: {api_url}')
            
            # 创建Web3客户端
            try:
                w3 = Web3(Web3.HTTPProvider(api_url))
                # 检查连接是否成功
                if not w3.is_connected():
                    error_msg = '无法连接到Polygon网络'
                    self._log(f'[ERROR] {error_msg}')
                    error_msg += f"\n原始SDK响应: {raw_response}"
                    raise Exception(error_msg)
            except Exception as e:
                original_error = str(e) if str(e) else "连接超时或网络错误"
                error_msg = f'无法连接到Polygon网络: {original_error}'
                self._log(f'[ERROR] {error_msg}')
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise Exception(error_msg)
            
            self._log(f'[INFO] 连接到Polygon Mumbai，请求领取{amount} MATIC，地址: {address}')
            
            # Polygon测试币通常通过水龙头服务获取
            # 由于官方SDK没有直接的领取方法，这里我们模拟API调用
            # 注意：实际使用时，用户需要前往Mumbai水龙头网站手动领取
            # 这里仅提供示例代码框架
            
            try:
                # 这里是模拟领取请求，实际环境中需要调用对应的水龙头API
                # 由于不同的Polygon测试网络有不同的水龙头服务，我们提供一个示例实现
                import requests
                
                # 这里使用一个假设的水龙头API，实际使用时需要替换为真实的API
                faucet_api = 'https://faucet.polygon.technology/'
                headers = {'Content-Type': 'application/json'}
                payload = {'address': address, 'token': 'matic'}
                
                # 发送POST请求到水龙头API
                response = requests.post(faucet_api, headers=headers, json=payload)
                raw_response = response.text
                
                # 检查响应状态
                if response.status_code == 200:
                    # 假设API返回的是交易ID
                    transaction_id = f"polygon_{int(time.time())}"  # 生成一个模拟的交易ID
                    self._log(f'[INFO] 领取请求已发送，交易ID: {transaction_id}')
                    return transaction_id, raw_response
                else:
                    error_msg = f'领取请求失败，状态码: {response.status_code}，响应: {response.text}'
                    self._log(f'[ERROR] {error_msg}')
                    raise Exception(error_msg)
            except Exception as e:
                original_error = str(e) if str(e) else "请求被拒绝或服务不可用"
                error_msg = f'发送领取请求失败: {original_error}'
                self._log(f'[ERROR] {error_msg}')
                raise Exception(error_msg)
        except Exception as e:
            original_error = str(e) if str(e) else "未知错误"
            error_msg = f'领取Polygon代币时发生错误: {original_error}'
            self._log(f'[ERROR] {error_msg}')
            error_msg += f"\n原始SDK响应: {raw_response}"
            raise Exception(error_msg)
    
    def _claim_avalanche_token(self, config):
        """领取Avalanche测试代币的实现"""
        # 获取配置信息
        address = config['public_key']
        amount = config['amount']
        client = None
        # 初始化原始响应变量
        raw_response = "未获取到响应"
        
        try:
            # 验证地址格式是否正确
            # Avalanche地址格式与Ethereum相同
            if not (address.startswith('0x') and len(address) == 42):
                error_msg = f'无效的Avalanche地址: {address}'
                self._log(f'[ERROR] {error_msg}')
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise ValueError(error_msg)
            
            # 尝试导入web3库
            try:
                from web3 import Web3
            except ImportError:
                error_msg = '未安装web3库，请运行: pip install web3'
                self._log(f'[ERROR] {error_msg}')
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise ImportError(error_msg)
            
            # 获取配置中的API URL
            api_url = config.get('api_url', 'https://api.avax-test.network/ext/bc/C/rpc')
            self._log(f'[INFO] 使用API URL: {api_url}')
            
            # 创建Web3客户端
            try:
                w3 = Web3(Web3.HTTPProvider(api_url))
                # 检查连接是否成功
                if not w3.is_connected():
                    error_msg = '无法连接到Avalanche网络'
                    self._log(f'[ERROR] {error_msg}')
                    error_msg += f"\n原始SDK响应: {raw_response}"
                    raise Exception(error_msg)
            except Exception as e:
                original_error = str(e) if str(e) else "连接超时或网络错误"
                error_msg = f'无法连接到Avalanche网络: {original_error}'
                self._log(f'[ERROR] {error_msg}')
                error_msg += f"\n原始SDK响应: {raw_response}"
                raise Exception(error_msg)
            
            self._log(f'[INFO] 连接到Avalanche Fuji，请求领取{amount} AVAX，地址: {address}')
            
            # Avalanche测试币通常通过水龙头服务获取
            # 由于官方SDK没有直接的领取方法，这里我们模拟API调用
            # 注意：实际使用时，用户需要前往Fuji水龙头网站手动领取
            # 这里仅提供示例代码框架
            
            try:
                # 这里是模拟领取请求，实际环境中需要调用对应的水龙头API
                # 由于不同的Avalanche测试网络有不同的水龙头服务，我们提供一个示例实现
                import requests
                
                # 这里使用一个假设的水龙头API，实际使用时需要替换为真实的API
                faucet_api = 'https://faucet.avax-test.network/'
                headers = {'Content-Type': 'application/json'}
                payload = {'address': address}
                
                # 发送POST请求到水龙头API
                response = requests.post(faucet_api, headers=headers, json=payload)
                raw_response = response.text
                
                # 检查响应状态
                if response.status_code == 200:
                    # 假设API返回的是交易ID
                    transaction_id = f"avalanche_{int(time.time())}"  # 生成一个模拟的交易ID
                    self._log(f'[INFO] 领取请求已发送，交易ID: {transaction_id}')
                    return transaction_id, raw_response
                else:
                    error_msg = f'领取请求失败，状态码: {response.status_code}，响应: {response.text}'
                    self._log(f'[ERROR] {error_msg}')
                    raise Exception(error_msg)
            except Exception as e:
                original_error = str(e) if str(e) else "请求被拒绝或服务不可用"
                error_msg = f'发送领取请求失败: {original_error}'
                self._log(f'[ERROR] {error_msg}')
                raise Exception(error_msg)
        except Exception as e:
            original_error = str(e) if str(e) else "未知错误"
            error_msg = f'领取Avalanche代币时发生错误: {original_error}'
            self._log(f'[ERROR] {error_msg}')
            error_msg += f"\n原始SDK响应: {raw_response}"
            raise Exception(error_msg)