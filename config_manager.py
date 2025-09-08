#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
区块链测试链代币自动领取工具 - 配置管理模块
"""

import json
import os
import platform


class ConfigManager:
    """配置管理器，负责保存和加载配置信息"""
    
    def __init__(self):
        """初始化配置管理器"""
        # 确定配置文件路径
        self.config_file = self._get_config_file_path()
        
        # 默认配置
        self.default_config = {
            'public_key': '',
            'chain': 'Solana',
            'interval': 300,  # 默认5分钟
            'amount': 10,     # 默认单次领取数量
            'retry_interval': 30  # 默认重试间隔30秒
        }
    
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
        return os.path.join(config_dir, 'config.json')
    
    def get_config(self):
        """获取配置信息"""
        try:
            # 检查配置文件是否存在
            if os.path.exists(self.config_file):
                # 读取配置文件
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 合并默认配置和用户配置，确保所有必要的键都存在
                    merged_config = self.default_config.copy()
                    merged_config.update(config)
                    return merged_config
            else:
                # 如果配置文件不存在，返回默认配置
                return self.default_config.copy()
        except Exception as e:
            # 发生错误时，返回默认配置
            print(f'读取配置文件时出错: {e}')
            return self.default_config.copy()
    
    def save_config(self, config):
        """保存配置信息"""
        try:
            # 合并用户配置和默认配置，确保所有必要的键都存在
            merged_config = self.default_config.copy()
            merged_config.update(config)
            
            # 保存配置到文件
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(merged_config, f, ensure_ascii=False, indent=4)
            
            return True
        except Exception as e:
            # 发生错误时，返回False
            print(f'保存配置文件时出错: {e}')
            return False
    
    def reset_config(self):
        """重置配置为默认值"""
        return self.save_config(self.default_config)
    
    def validate_config(self, config):
        """验证配置信息是否有效"""
        # 检查必要的键是否存在
        required_keys = ['public_key', 'chain', 'interval', 'amount', 'retry_interval']
        for key in required_keys:
            if key not in config:
                return False, f'缺少必要的配置项: {key}'
        
        # 验证公钥地址（简单验证，实际应用中可能需要更复杂的验证逻辑）
        if not config['public_key'].strip():
            return False, '公钥地址不能为空'
        
        # 验证时间间隔（必须为正数）
        if config['interval'] <= 0:
            return False, '领取间隔必须大于0'
        
        # 验证领取数量（必须为正数）
        if config['amount'] <= 0:
            return False, '领取数量必须大于0'
        
        # 验证重试间隔（必须为正数）
        if config['retry_interval'] <= 0:
            return False, '重试间隔必须大于0'
        
        return True, '配置有效'