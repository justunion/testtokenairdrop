#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
区块链测试链代币自动领取工具 - 数据存储模块
"""

import sqlite3
import os
import platform
import time


class DataManager:
    """数据管理器，负责SQLite数据库的操作和领取记录的管理"""
    
    def __init__(self):
        """初始化数据管理器"""
        # 确定数据库文件路径
        self.db_file = self._get_db_file_path()
        
        # 初始化数据库
        self._init_database()
    
    def _get_db_file_path(self):
        """获取数据库文件的路径"""
        # 根据操作系统确定数据文件存放位置
        if platform.system() == 'Windows':
            app_data = os.environ.get('APPDATA')
            data_dir = os.path.join(app_data, 'TokenClaimer')
        else:
            # macOS 和 Linux 系统
            data_dir = os.path.join(os.path.expanduser('~'), '.token_claimer')
        
        # 确保数据目录存在
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        
        # 返回数据库文件的完整路径
        return os.path.join(data_dir, 'token_claimer.db')
    
    def _init_database(self):
        """初始化数据库"""
        try:
            # 连接数据库
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # 创建领取记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS claim_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    chain TEXT NOT NULL,
                    address TEXT NOT NULL,
                    amount INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    transaction_id TEXT,
                    error_message TEXT
                )
            ''')
            
            # 提交更改
            conn.commit()
            
        except sqlite3.Error as e:
            print(f'初始化数据库时出错: {e}')
        finally:
            # 关闭连接
            if conn:
                conn.close()
    
    def add_claim_record(self, record):
        """添加领取记录"""
        try:
            # 连接数据库
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # 准备SQL语句
            sql = '''
                INSERT INTO claim_records 
                (timestamp, chain, address, amount, status, transaction_id, error_message) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            '''
            
            # 准备参数
            params = (
                record.get('timestamp', time.strftime('%Y-%m-%d %H:%M:%S')),
                record.get('chain', ''),
                record.get('address', ''),
                record.get('amount', 0),
                record.get('status', 'unknown'),
                record.get('transaction_id', None),
                record.get('error_message', None)
            )
            
            # 执行SQL语句
            cursor.execute(sql, params)
            
            # 提交更改
            conn.commit()
            
            return True
        except sqlite3.Error as e:
            print(f'添加领取记录时出错: {e}')
            return False
        finally:
            # 关闭连接
            if conn:
                conn.close()
    
    def get_claim_records(self, limit=100, offset=0):
        """获取领取记录"""
        try:
            # 连接数据库
            conn = sqlite3.connect(self.db_file)
            conn.row_factory = sqlite3.Row  # 使返回的结果可以通过列名访问
            cursor = conn.cursor()
            
            # 准备SQL语句
            sql = '''
                SELECT * FROM claim_records 
                ORDER BY timestamp DESC 
                LIMIT ? OFFSET ?
            '''
            
            # 执行SQL语句
            cursor.execute(sql, (limit, offset))
            
            # 获取结果
            records = cursor.fetchall()
            
            # 转换为字典列表
            result = []
            for record in records:
                result.append({
                    'id': record['id'],
                    'timestamp': record['timestamp'],
                    'chain': record['chain'],
                    'address': record['address'],
                    'amount': record['amount'],
                    'status': record['status'],
                    'transaction_id': record['transaction_id'],
                    'error_message': record['error_message']
                })
            
            return result
        except sqlite3.Error as e:
            print(f'获取领取记录时出错: {e}')
            return []
        finally:
            # 关闭连接
            if conn:
                conn.close()
    
    def get_record_count(self):
        """获取领取记录的总数"""
        try:
            # 连接数据库
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # 执行SQL语句
            cursor.execute('SELECT COUNT(*) FROM claim_records')
            
            # 获取结果
            count = cursor.fetchone()[0]
            
            return count
        except sqlite3.Error as e:
            print(f'获取记录总数时出错: {e}')
            return 0
        finally:
            # 关闭连接
            if conn:
                conn.close()
    
    def clear_records(self):
        """清空所有领取记录"""
        try:
            # 连接数据库
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # 执行SQL语句
            cursor.execute('DELETE FROM claim_records')
            
            # 提交更改
            conn.commit()
            
            return True
        except sqlite3.Error as e:
            print(f'清空记录时出错: {e}')
            return False
        finally:
            # 关闭连接
            if conn:
                conn.close()
    
    def get_records_by_status(self, status):
        """根据状态获取领取记录"""
        try:
            # 连接数据库
            conn = sqlite3.connect(self.db_file)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # 执行SQL语句
            cursor.execute(
                'SELECT * FROM claim_records WHERE status = ? ORDER BY timestamp DESC',
                (status,)
            )
            
            # 获取结果
            records = cursor.fetchall()
            
            # 转换为字典列表
            result = []
            for record in records:
                result.append({
                    'id': record['id'],
                    'timestamp': record['timestamp'],
                    'chain': record['chain'],
                    'address': record['address'],
                    'amount': record['amount'],
                    'status': record['status'],
                    'transaction_id': record['transaction_id'],
                    'error_message': record['error_message']
                })
            
            return result
        except sqlite3.Error as e:
            print(f'根据状态获取记录时出错: {e}')
            return []
        finally:
            # 关闭连接
            if conn:
                conn.close()
    
    def search_records(self, search_term):
        """搜索领取记录，根据地址、公链或状态进行模糊匹配"""
        try:
            # 连接数据库
            conn = sqlite3.connect(self.db_file)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # 准备SQL语句，使用LIKE进行模糊匹配
            sql = '''
                SELECT * FROM claim_records 
                WHERE address LIKE ? 
                OR chain LIKE ? 
                OR status LIKE ? 
                ORDER BY timestamp DESC
            '''
            
            # 准备参数，添加通配符
            search_pattern = f'%{search_term}%'
            params = (search_pattern, search_pattern, search_pattern)
            
            # 执行SQL语句
            cursor.execute(sql, params)
            
            # 获取结果
            records = cursor.fetchall()
            
            # 转换为字典列表
            result = []
            for record in records:
                result.append({
                    'id': record['id'],
                    'timestamp': record['timestamp'],
                    'chain': record['chain'],
                    'address': record['address'],
                    'amount': record['amount'],
                    'status': record['status'],
                    'transaction_id': record['transaction_id'],
                    'error_message': record['error_message']
                })
            
            return result
        except sqlite3.Error as e:
            print(f'搜索记录时出错: {e}')
            return []
        finally:
            # 关闭连接
            if conn:
                conn.close()