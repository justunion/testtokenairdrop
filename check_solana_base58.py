import sys

# 尝试查找Solana包中可能的base58功能
try:
    # 检查solders包，这是Solana的依赖
    import solders
    print('Found solders package')
    print('solders has attributes:', [attr for attr in dir(solders) if not attr.startswith('_')])
    
    # 检查solders中的pubkey和base58相关功能
    try:
        from solders.pubkey import Pubkey
        print('Found Pubkey class in solders.pubkey')
        # 测试Pubkey类是否有base58编解码功能
        try:
            # 示例公钥字符串
            pubkey_str = 'HXtBm8XZbxaTt41uqaKhwUAa6Z1aPyvJdsZVENiWsetg'
            pubkey = Pubkey.from_string(pubkey_str)
            print(f'Successfully created Pubkey from string: {pubkey}')
            print(f'Pubkey to base58 string: {pubkey.to_string()}')
        except Exception as e:
            print(f'Error using Pubkey: {e}')
    except ImportError as e:
        print(f'Could not import Pubkey: {e}')
        
    # 检查是否有其他base58相关模块
    try:
        import base64
        print('Found base64 module, which can be used as fallback')
    except ImportError:
        print('base64 module not found')
        
    # 检查Solana RPC API中是否有处理公钥的功能
    try:
        from solana.rpc.api import Client
        print('Found solana.rpc.api.Client')
        # 检查Client是否有处理公钥的相关方法
    except ImportError as e:
        print(f'Could not import Client: {e}')
        
except ImportError as e:
    print(f'Could not import solders: {e}')