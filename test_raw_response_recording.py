import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from token_claimer import TokenClaimer
import json

class MockConfigManager:
    def load_config(self):
        return {
            'public_key': 'HXtBm8XZbxaTt41uqaKhwUAa6Z1aPyvJdsZVENiWsetg',  # 测试地址
            'amount': 0.01,  # 减少领取金额以避免超过Testnet限制
            'chain': 'Solana',
            'retry_interval': 5
        }

class MockDataManager:
    def add_claim_record(self, record):
        print("\n=== 测试记录保存 ===")
        print(f"状态: {record['status']}")
        print(f"交易ID: {record['transaction_id']}")
        if record['error_message']:
            print(f"错误信息/原始响应:\n{record['error_message']}")
        else:
            print("没有错误信息或原始响应")
        return True

# 测试函数
def test_raw_response_recording():
    # 创建测试对象
    config_manager = MockConfigManager()
    data_manager = MockDataManager()
    token_claimer = TokenClaimer(config_manager, data_manager)
    
    # 设置回调函数来捕获记录
    received_record = None
    
    def record_callback(record):
        nonlocal received_record
        received_record = record
        data_manager.add_claim_record(record)
    
    def log_callback(message):
        print(f"[LOG] {message}")
    
    token_claimer.record_callback = record_callback
    token_claimer.log_callback = log_callback
    
    # 尝试执行一次领取操作
    print("\n开始测试...")
    config = config_manager.load_config()
    success = token_claimer._execute_claim(config)
    
    print(f"\n测试完成，领取{'成功' if success else '失败'}")
    
    # 检查记录是否包含原始响应信息
    if received_record and 'error_message' in received_record:
        if '原始SDK响应' in received_record['error_message']:
            print("✓ 成功：原始SDK响应信息已正确记录")
        else:
            print("✗ 失败：原始SDK响应信息未记录")
    else:
        print("✗ 失败：没有收到记录或记录中没有错误信息")

if __name__ == "__main__":
    test_raw_response_recording()