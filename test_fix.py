#!/usr/bin/env python3
"""测试current_chain_id初始化修复"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入必要的模块
from chain_config_manager import ChainConfigManager
from token_claimer_app import TokenClaimerApp

def test_current_chain_id_fix():
    """测试current_chain_id是否在初始化时被正确设置"""
    print("=== 测试 current_chain_id 初始化修复 ===")
    
    # 获取测试链配置
    chain_manager = ChainConfigManager()
    chains = chain_manager.get_chains()
    print(f"当前配置中的测试链: {[chain['name'] for chain in chains]}")
    
    # 检查TokenClaimerApp类中是否有current_chain_id属性
    if hasattr(TokenClaimerApp, 'current_chain_id'):
        print("current_chain_id 在类中定义为类属性")
    else:
        print("current_chain_id 未在类中定义为类属性")
    
    # 检查__init__方法中是否初始化了current_chain_id
    import inspect
    init_source = inspect.getsource(TokenClaimerApp.__init__)
    
    if 'self.current_chain_id' in init_source:
        print("✓ current_chain_id 在__init__方法中被初始化")
        # 查找初始化语句
        lines = init_source.split('\n')
        for i, line in enumerate(lines):
            if 'self.current_chain_id' in line and '=' in line:
                print(f"  初始化语句: {line.strip()}")
                break
    else:
        print("✗ current_chain_id 未在__init__方法中初始化")
        return False
    
    print("\n=== 修复验证完成 ===")
    return True

if __name__ == "__main__":
    test_current_chain_id_fix()