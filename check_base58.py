import sys

try:
    import base58
    print('Base58 module imported successfully')
except ImportError as e:
    print('Base58 import error:', e)
    # 尝试检查Solana包中是否有base58相关功能
    try:
        from solana.utils import base58 as solana_base58
        print('Found solana.utils.base58 module')
    except ImportError:
        print('Neither base58 nor solana.utils.base58 module found')