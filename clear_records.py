#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
清空所有领取记录脚本
"""

from data_manager import DataManager
import sys


def clear_all_records():
    """清空所有领取记录"""
    # 创建数据管理器实例
    data_manager = DataManager()
    
    # 获取当前记录数量
    current_count = data_manager.get_record_count()
    print(f'当前共有 {current_count} 条领取记录。')
    
    # 确认是否要清空记录
    confirm = input('确定要清空所有领取记录吗？(y/n): ')
    if confirm.lower() != 'y':
        print('操作已取消。')
        sys.exit(0)
    
    # 执行清空操作
    success = data_manager.clear_records()
    if success:
        print('所有领取记录已成功清空。')
    else:
        print('清空记录失败，请检查错误信息。')


if __name__ == '__main__':
    clear_all_records()