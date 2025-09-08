from solana.rpc.api import Client
from solders.pubkey import Pubkey

# 创建一个示例公钥（这个地址不会真的发送请求）
pubkey_str = 'HXtBm8XZbxaTt41uqaKhwUAa6Z1aPyvJdsZVENiWsetg'
pubkey = Pubkey.from_string(pubkey_str)

# 创建一个模拟的响应对象，用于检查其结构
class MockRequestAirdropResp:
    def __init__(self):
        # 模拟成功的响应
        self.value = 'simulated_transaction_id_123456789'

# 打印对象的属性和方法
def inspect_object(obj, obj_name):
    print(f'\n===== 检查 {obj_name} 对象 =====')
    print(f'类型: {type(obj)}')
    print(f'可访问的属性和方法: {[attr for attr in dir(obj) if not attr.startswith("_")]}')
    
    # 尝试访问可能的属性
    for attr in ['value', 'result', 'data', 'to_json']:
        if hasattr(obj, attr):
            try:
                value = getattr(obj, attr)
                print(f'属性 {attr} 的值: {value}')
                if callable(value):
                    try:
                        result = value()
                        print(f'调用 {attr}() 的结果: {result}')
                    except Exception as e:
                        print(f'调用 {attr}() 时出错: {e}')
            except Exception as e:
                print(f'访问 {attr} 属性时出错: {e}')

# 检查模拟对象
mock_resp = MockRequestAirdropResp()
inspect_object(mock_resp, 'MockRequestAirdropResp')

print('\n提示：在实际的Solana SDK中，RequestAirdropResp对象可能有不同的结构。')
print('通常，您可能需要使用.response属性获取原始响应，或直接访问.value属性获取交易ID。')
print('建议的修复方式是将检查响应的代码从字典访问方式改为对象属性访问方式。')