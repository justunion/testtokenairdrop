#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
区块链测试链代币自动领取工具 - 主GUI应用程序
"""

import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QLabel, QLineEdit, QPushButton, QTextEdit, QTableWidget, QTableWidgetItem,
    QComboBox, QSpinBox, QMessageBox, QGroupBox, QFormLayout, QSplitter, QSizePolicy,
    QDesktopWidget, QHeaderView
)
from PyQt5.QtGui import QBrush, QColor, QFont
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont
import time
import threading
from config_manager import ConfigManager
from data_manager import DataManager
from chain_config_manager import ChainConfigManager
from token_claimer import TokenClaimer


class TokenClaimerApp(QMainWindow):
    """代币领取工具的主窗口应用程序"""
    
    def __init__(self):
        super().__init__()
        
        # 初始化配置管理器和数据管理器
        self.config_manager = ConfigManager()
        self.data_manager = DataManager()
        
        # 初始化测试链配置管理器
        self.chain_config_manager = ChainConfigManager()
        
        # 初始化代币领取器
        self.token_claimer = TokenClaimer(self.chain_config_manager, self.data_manager)
        
        # 设置窗口标题和大小
        self.setWindowTitle('区块链测试链代币自动领取工具')
        
        # 获取屏幕大小
        desktop = QDesktopWidget()
        screen_geometry = desktop.availableGeometry()
        screen_width = screen_geometry.width()
        screen_height = screen_geometry.height()
        
        # 设置窗口大小为屏幕的70%，保持合适的界面大小
        self.window_width = int(screen_width * 0.7)
        self.window_height = int(screen_height * 0.7)
        self.resize(self.window_width, self.window_height)
        
        # 计算窗口居中的位置
        x = (screen_width - self.window_width) // 2
        y = (screen_height - self.window_height) // 2
        self.move(x, y)
        
        # 初始化UI
        self.init_ui()
        
        # 加载配置
        self.load_config()
        
        # 加载领取记录
        self.load_claim_records()
        
        # 初始化运行中测试链集合
        self.running_chains = set()
        
        # 初始化当前选择的测试链ID
        self.current_chain_id = None
        
        # 初始化领取控制按钮（虽然不在界面显示，但仍需要这些按钮来处理逻辑）
        self.start_button = QPushButton()
        from PyQt5.QtGui import QIcon
        self.start_button.setIcon(QIcon('d:/testtokenairdrop/icons/start.svg'))
        self.start_button.clicked.connect(self.start_claiming)
        self.start_button.setStyleSheet('border: none; background-color: transparent;')
        
        self.stop_button = QPushButton()
        self.stop_button.setIcon(QIcon('d:/testtokenairdrop/icons/stop.svg'))
        self.stop_button.clicked.connect(self.stop_claiming)
        self.stop_button.setStyleSheet('border: none; background-color: transparent;')
        self.stop_button.setEnabled(False)
    
    def init_ui(self):
        """初始化用户界面"""
        # 创建主布局
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # 创建标签页控件
        self.tabs = QTabWidget()
        
        # 创建测试链配置标签页
        self.chain_config_tab = QWidget()
        self.init_chain_config_tab()
        self.tabs.addTab(self.chain_config_tab, '测试链配置')
        
        # 创建日志标签页
        self.log_tab = QWidget()
        self.init_log_tab()
        self.tabs.addTab(self.log_tab, '日志')
        
        # 创建领取记录标签页
        self.records_tab = QWidget()
        self.init_records_tab()
        self.tabs.addTab(self.records_tab, '领取记录')
        
        # 添加标签页到主布局
        main_layout.addWidget(self.tabs)
    

    
    def init_log_tab(self):
        """初始化日志标签页"""
        layout = QVBoxLayout(self.log_tab)
        
        # 创建日志显示区域
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        # 设置日志文本的行间距和字体
        self.log_text.setStyleSheet("QTextEdit { line-height: 1.5; font-size: 12px; }")
        
        # 添加到布局
        layout.addWidget(self.log_text)
    
    def init_records_tab(self):
        """初始化领取记录标签页"""
        layout = QVBoxLayout(self.records_tab)
        
        # 创建搜索区域
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('搜索地址、公链或状态...')
        
        search_button = QPushButton()
        from PyQt5.QtGui import QIcon
        search_button.setIcon(QIcon('d:/testtokenairdrop/icons/search.svg'))
        search_button.setToolTip('搜索')
        search_button.clicked.connect(self.search_records)
        search_button.setStyleSheet('border: none; background-color: transparent;')
        

        
        # 设置搜索框更大尺寸
        self.search_input.setMinimumHeight(40)
        self.search_input.setStyleSheet("QLineEdit { padding: 10px; font-size: 14px; }")
        # 设置输入框大小策略为扩展
        self.search_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_button)
        
        # 创建表格显示领取记录
        self.records_table = QTableWidget()
        self.records_table.setColumnCount(6)  # 增加一列用于显示错误信息
        self.records_table.setHorizontalHeaderLabels(['时间', '公链', '地址', '数量', '状态', '失败原因'])
        self.records_table.setShowGrid(False)  # 移除表格线
        self.records_table.horizontalHeader().setStyleSheet("QHeaderView::section { border: 0px; }")  # 移除表头线
        
        # 设置表格列宽
        self.records_table.horizontalHeader().setSectionResizeMode(0, 180)
        self.records_table.horizontalHeader().setSectionResizeMode(1, 80)
        self.records_table.horizontalHeader().setSectionResizeMode(2, 250)
        self.records_table.horizontalHeader().setSectionResizeMode(3, 80)
        self.records_table.horizontalHeader().setSectionResizeMode(4, 120)
        self.records_table.horizontalHeader().setSectionResizeMode(5, 300)  # 为错误信息预留较宽的列
        
        # 设置行高
        self.records_table.verticalHeader().setDefaultSectionSize(30)
        
        # 添加到布局
        layout.addLayout(search_layout)
        layout.addWidget(self.records_table)
    
    def load_config(self):
        """加载配置信息"""
        # 初始化运行中测试链集合
        self.running_chains = set()
        
        # 加载测试链配置
        self.load_chain_config()
        
    def init_chain_config_tab(self):
        """初始化测试链配置标签页"""
        layout = QVBoxLayout(self.chain_config_tab)
        
        # 创建主分割器，将界面分为左右两部分
        main_splitter = QSplitter(Qt.Horizontal)
        # 设置分割器初始大小，左侧400，右侧更宽
        main_splitter.setSizes([400, self.window_width - 450])

        # 左侧：测试链列表
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        # 左侧按钮区域
        left_button_layout = QHBoxLayout()
        
        # 添加弹性空间使按钮靠右
        left_button_layout.addStretch(1)
        
        self.add_chain_button = QPushButton()
        from PyQt5.QtGui import QIcon
        self.add_chain_button.setIcon(QIcon('d:/testtokenairdrop/icons/add.svg'))
        self.add_chain_button.setToolTip('新增测试链')
        self.add_chain_button.clicked.connect(self.add_chain_dialog)
        self.add_chain_button.setStyleSheet('border: none; background-color: transparent;')
        left_button_layout.addWidget(self.add_chain_button)
        
        self.edit_chain_button = QPushButton()
        self.edit_chain_button.setIcon(QIcon('d:/testtokenairdrop/icons/edit.svg'))
        self.edit_chain_button.setToolTip('修改测试链')
        self.edit_chain_button.clicked.connect(self.edit_chain_dialog)
        self.edit_chain_button.setStyleSheet('border: none; background-color: transparent;')
        self.edit_chain_button.setEnabled(False)
        left_button_layout.addWidget(self.edit_chain_button)
        
        self.delete_chain_button = QPushButton()
        self.delete_chain_button.setIcon(QIcon('d:/testtokenairdrop/icons/delete.svg'))
        self.delete_chain_button.setToolTip('删除测试链')
        self.delete_chain_button.clicked.connect(self.delete_chain)
        self.delete_chain_button.setStyleSheet('border: none; background-color: transparent;')
        self.delete_chain_button.setEnabled(False)
        left_button_layout.addWidget(self.delete_chain_button)
        
        # 测试链列表表格
        self.chains_table = QTableWidget()
        self.chains_table.setColumnCount(5)
        self.chains_table.setHorizontalHeaderLabels(['ID', '测试链名称', '代币名称', 'API URL', '状态'])
        self.chains_table.setShowGrid(False)  # 移除表格线
        self.chains_table.horizontalHeader().setStyleSheet("QHeaderView::section { border: 0px; }")  # 移除表头线
        
        # 设置表格列宽
        self.chains_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)  # ID列根据内容调整
        self.chains_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)  # 测试链名称列根据内容调整
        self.chains_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)  # 代币名称列根据内容调整
        self.chains_table.setColumnWidth(3, 180)  # API URL列设置为固定宽度
        #self.chains_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)  # 状态列根据内容调整
        self.chains_table.setColumnWidth(4, 50)
        
        # 设置行高
        self.chains_table.verticalHeader().setDefaultSectionSize(30)


        # 连接表格选择事件
        self.chains_table.itemSelectionChanged.connect(self.on_chain_selected)
        
        # 添加到左侧布局
        left_layout.addLayout(left_button_layout)
        left_layout.addWidget(self.chains_table)
        
        # 右侧：测试链详情（领取策略和账号列表）
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        # 创建详情标签页控件
        self.detail_tabs = QTabWidget()
        
        # 领取策略标签页
        self.claim_strategy_tab = QWidget()
        strategy_layout = QVBoxLayout(self.claim_strategy_tab)
        
        # 策略设置表单
        strategy_group = QGroupBox('领取策略配置')
        strategy_form_layout = QFormLayout()
        
        # 单次领取数量
        self.strategy_amount_spin = QSpinBox()
        self.strategy_amount_spin.setRange(1, 100)
        self.strategy_amount_spin.setValue(10)
        strategy_form_layout.addRow('单次领取数量:', self.strategy_amount_spin)
        
        # 成功后间隔时间（秒）
        self.success_interval_spin = QSpinBox()
        self.success_interval_spin.setRange(1, 86400)  # 最多一天
        self.success_interval_spin.setValue(300)  # 默认5分钟(300秒)
        strategy_form_layout.addRow('成功后间隔(秒):', self.success_interval_spin)
        
        # 失败后重试时间（秒）
        self.retry_interval_spin = QSpinBox()
        self.retry_interval_spin.setRange(1, 86400)  # 最多一天
        self.retry_interval_spin.setValue(3600)  # 默认1小时(3600秒)
        strategy_form_layout.addRow('失败后重试(秒):', self.retry_interval_spin)
        
        # 最大重试次数
        self.max_retries_spin = QSpinBox()
        self.max_retries_spin.setRange(1, 10)
        self.max_retries_spin.setValue(3)
        strategy_form_layout.addRow('最大重试次数:', self.max_retries_spin)
        
        strategy_group.setLayout(strategy_form_layout)
        
        # 策略按钮区域
        strategy_button_layout = QHBoxLayout()
        
        # 添加弹性空间使按钮靠右
        strategy_button_layout.addStretch(1)
        
        self.save_strategy_button = QPushButton()
        from PyQt5.QtGui import QIcon
        self.save_strategy_button.setIcon(QIcon('d:/testtokenairdrop/icons/save.svg'))
        self.save_strategy_button.setToolTip('保存策略')
        self.save_strategy_button.clicked.connect(self.save_claim_strategy)
        self.save_strategy_button.setStyleSheet('border: none; background-color: transparent;')
        self.save_strategy_button.setEnabled(False)
        strategy_button_layout.addWidget(self.save_strategy_button)
        
        self.start_chain_button = QPushButton()
        self.start_chain_button.setIcon(QIcon('d:/testtokenairdrop/icons/start.svg'))
        self.start_chain_button.setStyleSheet('border: none; background-color: transparent;')
        self.start_chain_button.setToolTip('开始领取')
        self.start_chain_button.clicked.connect(self.start_chain_claiming)
        self.start_chain_button.setEnabled(False)
        strategy_button_layout.addWidget(self.start_chain_button)
        
        self.stop_chain_button = QPushButton()
        self.stop_chain_button.setIcon(QIcon('d:/testtokenairdrop/icons/stop.svg'))
        self.stop_chain_button.setStyleSheet('border: none; background-color: transparent;')
        self.stop_chain_button.setToolTip('停止领取')
        self.stop_chain_button.clicked.connect(self.stop_chain_claiming)
        self.stop_chain_button.setEnabled(False)
        strategy_button_layout.addWidget(self.stop_chain_button)
        
        self.reset_retries_button = QPushButton()
        self.reset_retries_button.setIcon(QIcon('d:/testtokenairdrop/icons/refresh.svg'))
        self.reset_retries_button.setStyleSheet('border: none; background-color: transparent;')
        self.reset_retries_button.setToolTip('重置重试状态')
        self.reset_retries_button.clicked.connect(self.reset_retries_status)
        self.reset_retries_button.setEnabled(False)
        strategy_button_layout.addWidget(self.reset_retries_button)
        
        # 添加到策略标签页布局，移除不必要的伸缩空间
        strategy_layout.addWidget(strategy_group)
        strategy_layout.addLayout(strategy_button_layout)
        
        # 账号列表标签页
        self.accounts_tab = QWidget()
        accounts_layout = QVBoxLayout(self.accounts_tab)
        # 设置布局边距为0，确保与左侧对齐
        accounts_layout.setContentsMargins(0, 0, 0, 0)
        
        # 账号列表按钮区域
        accounts_button_layout = QHBoxLayout()
        # 设置按钮布局边距为0，使按钮更靠近顶部
        accounts_button_layout.setContentsMargins(0, 0, 0, 0)
        
        # 添加弹性空间使按钮靠右
        accounts_button_layout.addStretch(1)
        
        self.add_account_button = QPushButton()
        from PyQt5.QtGui import QIcon
        self.add_account_button.setIcon(QIcon('d:/testtokenairdrop/icons/add.svg'))
        self.add_account_button.setToolTip('添加账号')
        self.add_account_button.clicked.connect(self.add_account_dialog)
        self.add_account_button.setStyleSheet('border: none; background-color: transparent;')
        self.add_account_button.setEnabled(False)
        accounts_button_layout.addWidget(self.add_account_button)
        
        self.edit_account_button = QPushButton()
        self.edit_account_button.setIcon(QIcon('d:/testtokenairdrop/icons/edit.svg'))
        self.edit_account_button.setToolTip('编辑账号')
        self.edit_account_button.clicked.connect(self.edit_account_dialog)
        self.edit_account_button.setStyleSheet('border: none; background-color: transparent;')
        self.edit_account_button.setEnabled(False)
        accounts_button_layout.addWidget(self.edit_account_button)
        
        self.delete_account_button = QPushButton()
        self.delete_account_button.setIcon(QIcon('d:/testtokenairdrop/icons/delete.svg'))
        self.delete_account_button.setToolTip('删除账号')
        self.delete_account_button.clicked.connect(self.delete_account)
        self.delete_account_button.setStyleSheet('border: none; background-color: transparent;')
        self.delete_account_button.setEnabled(False)
        accounts_button_layout.addWidget(self.delete_account_button)
        
        # 账号列表表格
        self.accounts_table = QTableWidget()
        self.accounts_table.setColumnCount(4)
        self.accounts_table.setHorizontalHeaderLabels(['公钥地址', '账号名称', '当前余额', '状态'])
        self.accounts_table.setShowGrid(False)  # 移除表格线
        self.accounts_table.horizontalHeader().setStyleSheet("QHeaderView::section { border: 0px; }")  # 移除表头线
        
        # 设置表格列宽
        self.accounts_table.setColumnWidth(0, 350)  # 公钥地址列设置为固定宽度
        self.accounts_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)  # 账号名称列根据内容调整
        self.accounts_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)  # 当前余额列根据内容调整
        self.accounts_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)  # 状态列根据内容调整
        
        # 设置行高
        self.accounts_table.verticalHeader().setDefaultSectionSize(30)
        
        # 连接账号表格选择事件
        self.accounts_table.itemSelectionChanged.connect(self.on_account_selected)
        
        # 添加到账号标签页布局，不添加额外的伸缩空间
        accounts_layout.addLayout(accounts_button_layout)
        accounts_layout.addWidget(self.accounts_table)
        
        # 添加标签页到详情标签页控件
        self.detail_tabs.addTab(self.claim_strategy_tab, "领取策略")
        self.detail_tabs.addTab(self.accounts_tab, "账号列表")
        
        # 添加到右侧布局
        right_layout.addWidget(self.detail_tabs)
        
        # 添加左右控件到分割器
        main_splitter.addWidget(left_widget)
        main_splitter.addWidget(right_widget)
        
        # 设置分割器初始大小，让左侧占40%，右侧占60%
        main_splitter.setSizes([400, 600])
        
        # 添加到主布局
        layout.addWidget(main_splitter)
    
    def load_chain_config(self):
        """加载测试链配置"""
        # 清空表格
        self.chains_table.setRowCount(0)
        
        # 获取所有测试链配置
        chains = self.chain_config_manager.get_chains()
        
        # 填充表格
        for chain in chains:
            row_position = self.chains_table.rowCount()
            self.chains_table.insertRow(row_position)
            
            # 设置表格数据
            self.chains_table.setItem(row_position, 0, QTableWidgetItem(chain.get('id', '')))
            self.chains_table.setItem(row_position, 1, QTableWidgetItem(chain.get('name', '')))
            self.chains_table.setItem(row_position, 2, QTableWidgetItem(chain.get('token_name', '')))
            self.chains_table.setItem(row_position, 3, QTableWidgetItem(chain.get('api_url', '')))
            
            # 显示测试链状态（运行中或已停止）
            status_item = QTableWidgetItem()
            if hasattr(self, 'running_chains') and chain.get('id') in self.running_chains:
                status_item.setText('运行中')
            else:
                status_item.setText('已停止')
            self.chains_table.setItem(row_position, 4, status_item)
    
    def on_chain_selected(self):
        """当选择测试链时触发"""
        selected_rows = len(self.chains_table.selectedItems())
        self.edit_chain_button.setEnabled(selected_rows > 0)
        self.delete_chain_button.setEnabled(selected_rows > 0)
        
        # 启用/禁用账号管理相关按钮
        self.add_account_button.setEnabled(selected_rows > 0)
        
        # 如果选择了单个测试链，加载其详情
        if selected_rows > 0 and self.chains_table.selectedIndexes()[0].row() >= 0:
            row = self.chains_table.selectedIndexes()[0].row()
            chain_id = self.chains_table.item(row, 0).text()
            
            # 保存当前选中的测试链ID
            self.current_chain_id = chain_id
            
            # 加载领取策略
            self.load_claim_strategy(chain_id)
            
            # 加载账号列表
            self.load_accounts(chain_id)
            
            # 启用/禁用策略保存和控制按钮
            self.save_strategy_button.setEnabled(True)
            
            # 设置启动/停止按钮状态
            if hasattr(self, 'running_chains') and chain_id in self.running_chains:
                self.start_chain_button.setEnabled(False)
                self.stop_chain_button.setEnabled(True)
            else:
                self.start_chain_button.setEnabled(True)
                self.stop_chain_button.setEnabled(False)
        else:
            # 清除当前选中的测试链ID
            self.current_chain_id = None
            
            # 清空策略表单和账号列表
            self.clear_claim_strategy()
            self.clear_accounts()
            
            # 禁用相关按钮
            self.save_strategy_button.setEnabled(False)
            self.start_chain_button.setEnabled(False)
            self.stop_chain_button.setEnabled(False)
            self.add_account_button.setEnabled(False)
            self.edit_account_button.setEnabled(False)
            self.delete_account_button.setEnabled(False)
    
    def add_chain_dialog(self):
        """打开新增测试链对话框"""
        # 创建对话框
        from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDialogButtonBox
        
        dialog = QDialog(self)
        dialog.setWindowTitle('新增测试链')
        dialog.resize(500, 300)  # 扩大窗口尺寸
        layout = QFormLayout(dialog)
        
        # 创建输入框
        name_input = QLineEdit()
        api_url_input = QLineEdit()
        token_name_input = QLineEdit()
        description_input = QLineEdit()
        
        # 添加到表单
        layout.addRow('测试链名称:', name_input)
        layout.addRow('API地址:', api_url_input)
        layout.addRow('代币名称:', token_name_input)
        layout.addRow('描述:', description_input)
        
        # 添加按钮
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        # 显示对话框
        if dialog.exec_():
            # 创建测试链配置
            chain_config = {
                'name': name_input.text(),
                'api_url': api_url_input.text(),
                'token_name': token_name_input.text(),
                'description': description_input.text()
            }
            
            # 添加测试链
            is_success, message = self.chain_config_manager.add_chain(chain_config)
            if is_success:
                QMessageBox.information(self, '成功', message)
                self.load_chain_config()
            else:
                QMessageBox.warning(self, '失败', message)
    
    def edit_chain_dialog(self):
        """打开修改测试链对话框"""
        # 获取选中的测试链
        selected_rows = self.chains_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, '警告', '请先选择要修改的测试链')
            return
        
        # 获取选中行的数据
        row = selected_rows[0].row()
        chain_id = self.chains_table.item(row, 0).text()
        
        # 获取测试链配置
        chain_config = self.chain_config_manager.get_chain_by_id(chain_id)
        if not chain_config:
            QMessageBox.warning(self, '警告', '未找到测试链配置')
            return
        
        # 创建对话框
        from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDialogButtonBox
        
        dialog = QDialog(self)
        dialog.setWindowTitle('修改测试链')
        dialog.resize(500, 300)  # 扩大窗口尺寸
        layout = QFormLayout(dialog)
        
        # 创建输入框并填充数据
        name_input = QLineEdit(chain_config.get('name', ''))
        api_url_input = QLineEdit(chain_config.get('api_url', ''))
        token_name_input = QLineEdit(chain_config.get('token_name', ''))
        description_input = QLineEdit(chain_config.get('description', ''))
        
        # 添加到表单
        layout.addRow('测试链名称:', name_input)
        layout.addRow('API地址:', api_url_input)
        layout.addRow('代币名称:', token_name_input)
        layout.addRow('描述:', description_input)
        
        # 添加按钮
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        # 显示对话框
        if dialog.exec_():
            # 创建更新后的测试链配置
            updated_config = {
                'name': name_input.text(),
                'api_url': api_url_input.text(),
                'token_name': token_name_input.text(),
                'description': description_input.text()
            }
            
            # 更新测试链
            is_success, message = self.chain_config_manager.update_chain(chain_id, updated_config)
            if is_success:
                QMessageBox.information(self, '成功', message)
                self.load_chain_config()
            else:
                QMessageBox.warning(self, '失败', message)
    
    def delete_chain(self):
        """删除测试链"""
        # 获取选中的测试链
        selected_rows = self.chains_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, '警告', '请先选择要删除的测试链')
            return
        
        # 获取选中行的数据
        row = selected_rows[0].row()
        chain_id = self.chains_table.item(row, 0).text()
        chain_name = self.chains_table.item(row, 1).text()
        
        # 确认删除
        reply = QMessageBox.question(
            self, '确认删除', f'确定要删除测试链 "{chain_name}" 吗？',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 删除测试链
            is_success, message = self.chain_config_manager.delete_chain(chain_id)
            if is_success:
                QMessageBox.information(self, '成功', message)
                self.load_chain_config()
            else:
                QMessageBox.warning(self, '失败', message)
    

    
    def load_claim_strategy(self, chain_id):
        """加载测试链的领取策略"""
        # 获取测试链配置
        chain_config = self.chain_config_manager.get_chain_by_id(chain_id)
        if not chain_config:
            return
        
        # 获取领取策略
        claim_strategy = chain_config.get('claim_strategy', {})
        
        # 填充策略表单
        self.strategy_amount_spin.setValue(claim_strategy.get('amount', 10))
        self.success_interval_spin.setValue(claim_strategy.get('success_interval', 5))
        self.retry_interval_spin.setValue(claim_strategy.get('retry_interval', 3600))  # 修改为与chain_config_manager一致的默认值（1小时）
        self.max_retries_spin.setValue(claim_strategy.get('max_retries', 3))
    
    def clear_claim_strategy(self):
        """清空领取策略表单"""
        self.strategy_amount_spin.setValue(10)
        self.success_interval_spin.setValue(5)
        self.retry_interval_spin.setValue(3600)  # 修改为与chain_config_manager一致的默认值（1小时）
        self.max_retries_spin.setValue(3)
    
    def save_claim_strategy(self):
        """保存测试链的领取策略"""
        if not hasattr(self, 'current_chain_id') or not self.current_chain_id:
            QMessageBox.warning(self, '警告', '请先选择测试链')
            return
        
        # 获取完整的测试链配置
        chain_config = self.chain_config_manager.get_chain_by_id(self.current_chain_id)
        if not chain_config:
            QMessageBox.warning(self, '警告', '未找到测试链配置')
            return
        
        # 创建领取策略配置
        claim_strategy = {
            'amount': self.strategy_amount_spin.value(),
            'success_interval': self.success_interval_spin.value(),
            'retry_interval': self.retry_interval_spin.value(),
            'max_retries': self.max_retries_spin.value()
        }
        
        # 更新测试链配置中的领取策略
        chain_config['claim_strategy'] = claim_strategy
        
        # 更新测试链配置
        is_success, message = self.chain_config_manager.update_chain(self.current_chain_id, chain_config)
        if is_success:
            QMessageBox.information(self, '成功', '领取策略已保存')
        else:
            QMessageBox.warning(self, '失败', message)
    
    def load_accounts(self, chain_id):
        """加载测试链的账号列表"""
        # 清空表格
        self.accounts_table.setRowCount(0)
        
        # 获取测试链配置
        chain_config = self.chain_config_manager.get_chain_by_id(chain_id)
        if not chain_config:
            return
        
        # 获取账号列表
        accounts = chain_config.get('accounts', [])
        
        # 填充表格
        for account in accounts:
            row_position = self.accounts_table.rowCount()
            self.accounts_table.insertRow(row_position)
            
            # 设置表格数据
            self.accounts_table.setItem(row_position, 0, QTableWidgetItem(account.get('public_key', '')))
            self.accounts_table.setItem(row_position, 1, QTableWidgetItem(account.get('name', '')))
            
            # 显示余额（这里可以通过SDK获取实时余额）
            balance_item = QTableWidgetItem(str(account.get('balance', 0)))
            self.accounts_table.setItem(row_position, 2, balance_item)
            
            # 显示账号状态
            status_item = QTableWidgetItem(account.get('status', '正常'))
            self.accounts_table.setItem(row_position, 3, status_item)
    
    def clear_accounts(self):
        """清空账号列表"""
        self.accounts_table.setRowCount(0)
    
    def on_account_selected(self):
        """当选择账号时触发"""
        selected_rows = len(self.accounts_table.selectedItems())
        if selected_rows > 0:
            self.edit_account_button.setEnabled(True)
            self.delete_account_button.setEnabled(True)
        else:
            self.edit_account_button.setEnabled(False)
            self.delete_account_button.setEnabled(False)
    
    def add_account_dialog(self):
        """打开新增账号对话框"""
        if not hasattr(self, 'current_chain_id') or not self.current_chain_id:
            QMessageBox.warning(self, '警告', '请先选择测试链')
            return
        
        # 创建对话框
        from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDialogButtonBox
        
        dialog = QDialog(self)
        dialog.setWindowTitle('新增账号')
        layout = QFormLayout(dialog)
        
        # 创建输入框
        public_key_input = QLineEdit()
        name_input = QLineEdit()
        
        # 添加到表单
        layout.addRow('公钥地址:', public_key_input)
        layout.addRow('账号名称:', name_input)
        
        # 添加按钮
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        # 显示对话框
        if dialog.exec_():
            # 创建账号配置
            account_config = {
                'public_key': public_key_input.text(),
                'name': name_input.text(),
                'balance': 0,  # 初始余额为0
                'status': '正常'
            }
            
            # 添加账号
            is_success, message = self.chain_config_manager.add_account(self.current_chain_id, account_config)
            if is_success:
                QMessageBox.information(self, '成功', message)
                self.load_accounts(self.current_chain_id)
            else:
                QMessageBox.warning(self, '失败', message)
    
    def edit_account_dialog(self):
        """打开修改账号对话框"""
        if not hasattr(self, 'current_chain_id') or not self.current_chain_id:
            QMessageBox.warning(self, '警告', '请先选择测试链')
            return
        
        # 获取选中的账号
        selected_rows = self.accounts_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, '警告', '请先选择要修改的账号')
            return
        
        # 获取选中行的数据
        row = selected_rows[0].row()
        public_key = self.accounts_table.item(row, 0).text()
        name = self.accounts_table.item(row, 1).text()
        
        # 创建对话框
        from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDialogButtonBox
        
        dialog = QDialog(self)
        dialog.setWindowTitle('修改账号')
        layout = QFormLayout(dialog)
        
        # 创建输入框并填充数据
        public_key_input = QLineEdit(public_key)
        public_key_input.setReadOnly(True)  # 公钥不可修改
        name_input = QLineEdit(name)
        
        # 添加到表单
        layout.addRow('公钥地址:', public_key_input)
        layout.addRow('账号名称:', name_input)
        
        # 添加按钮
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        # 显示对话框
        if dialog.exec_():
            # 创建更新后的账号配置
            updated_config = {
                'name': name_input.text()
            }
            
            # 更新账号
            is_success, message = self.chain_config_manager.update_account(self.current_chain_id, public_key, updated_config)
            if is_success:
                QMessageBox.information(self, '成功', message)
                self.load_accounts(self.current_chain_id)
            else:
                QMessageBox.warning(self, '失败', message)
    
    def delete_account(self):
        """删除账号"""
        if not hasattr(self, 'current_chain_id') or not self.current_chain_id:
            QMessageBox.warning(self, '警告', '请先选择测试链')
            return
        
        # 获取选中的账号
        selected_rows = self.accounts_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, '警告', '请先选择要删除的账号')
            return
        
        # 获取选中行的数据
        row = selected_rows[0].row()
        public_key = self.accounts_table.item(row, 0).text()
        name = self.accounts_table.item(row, 1).text()
        
        # 确认删除
        reply = QMessageBox.question(
            self, '确认删除', f'确定要删除账号 "{name}" 吗？',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 删除账号
            is_success, message = self.chain_config_manager.delete_account(self.current_chain_id, public_key)
            if is_success:
                QMessageBox.information(self, '成功', message)
                self.load_accounts(self.current_chain_id)
            else:
                QMessageBox.warning(self, '失败', message)
    
    def refresh_account_balances(self):
        """刷新账号余额"""
        if not hasattr(self, 'current_chain_id') or self.current_chain_id is None:
            QMessageBox.warning(self, '警告', '请先选择测试链')
            return
        
        # 这里可以通过SDK获取实时余额，暂时模拟更新
        for row in range(self.accounts_table.rowCount()):
            # 模拟随机余额
            import random
            balance = random.uniform(0, 100)
            self.accounts_table.setItem(row, 2, QTableWidgetItem(f'{balance:.2f}'))
        
        # 添加到日志
        chain_config = self.chain_config_manager.get_chain_by_id(self.current_chain_id)
        if chain_config:
            chain_name = chain_config.get('name', '未知测试链')
            self.log_text.append(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] 已刷新{chain_name}的账号余额')
    
    def start_chain_claiming(self):
        """开始测试链的领取过程"""
        if not hasattr(self, 'current_chain_id') or self.current_chain_id is None:
            QMessageBox.warning(self, '警告', '请先选择测试链')
            return
        
        # 保存当前选中的测试链ID，防止在load_chain_config后丢失
        selected_chain_id = self.current_chain_id
        
        # 获取测试链配置
        chain_config = self.chain_config_manager.get_chain_by_id(selected_chain_id)
        if not chain_config:
            QMessageBox.warning(self, '警告', '未找到测试链配置')
            return
        
        # 获取账号列表
        accounts = chain_config.get('accounts', [])
        if not accounts:
            QMessageBox.warning(self, '警告', '请先添加账号')
            return
        
        # 更新按钮状态
        self.start_chain_button.setEnabled(False)
        self.stop_chain_button.setEnabled(True)
        
        # 添加到运行中测试链集合
        self.running_chains.add(selected_chain_id)
        
        # 刷新测试链列表状态
        self.load_chain_config()
        
        # 重新选中之前的测试链
        self.current_chain_id = selected_chain_id
        
        # 添加日志
        chain_name = chain_config.get('name', '未知测试链')
        self.log_text.append(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] 开始测试链 "{chain_name}" 的代币领取...')
        
        # 在独立线程中执行领取逻辑，使用ClaimerThread确保设置了正确的回调
        self.token_claimer.set_current_chain(selected_chain_id)
        self.claimer_thread = ClaimerThread(self.token_claimer)
        self.claimer_thread.log_signal.connect(self.add_log)
        self.claimer_thread.record_signal.connect(self.add_record)
        self.claimer_thread.error_signal.connect(self.on_claimer_error)
        self.claimer_thread.start()
        
    def on_claimer_error(self, error_message):
        """处理领取线程中的错误"""
        # 记录错误日志
        self.log_text.append(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] {error_message}')
        
        # 从运行中测试链集合中移除
        if hasattr(self, 'current_chain_id') and hasattr(self, 'running_chains') and self.current_chain_id in self.running_chains:
            self.running_chains.remove(self.current_chain_id)
        
        # 更新UI状态（需要在主线程中执行）
        from PyQt5.QtCore import QMetaObject, Qt
        QMetaObject.invokeMethod(self, "load_chain_config", Qt.QueuedConnection)
        
        # 在主线程中启用/禁用按钮
        QMetaObject.invokeMethod(self.start_chain_button, "setEnabled", Qt.QueuedConnection, Qt.ArgBool, True)
        QMetaObject.invokeMethod(self.stop_chain_button, "setEnabled", Qt.QueuedConnection, Qt.ArgBool, False)
    
    def _run_claimer(self):
        """[已废弃] 在独立线程中运行代币领取器"""
        # 这个方法已经被废弃，使用ClaimerThread替代
        pass
    
    def stop_chain_claiming(self):
        """停止测试链的领取过程"""
        if not hasattr(self, 'current_chain_id') or self.current_chain_id is None:
            QMessageBox.warning(self, '警告', '请先选择测试链')
            return
        
        # 从运行中测试链集合中移除
        if hasattr(self, 'running_chains') and self.current_chain_id in self.running_chains:
            self.running_chains.remove(self.current_chain_id)
        
        # 刷新测试链列表状态
        self.load_chain_config()
        
        # 更新按钮状态
        # 只有当所有账号都未达到最大重试次数时才启用开始按钮
        if not hasattr(self.token_claimer, '_all_accounts_reached_max_retries') or not self.token_claimer._all_accounts_reached_max_retries:
            self.start_chain_button.setEnabled(True)
            self.reset_retries_button.setEnabled(False)
        else:
            self.start_chain_button.setEnabled(False)
            self.reset_retries_button.setEnabled(True)
        self.stop_chain_button.setEnabled(False)
        
        # 实际停止领取过程
        self.token_claimer.stop()
        
        # 添加日志
        chain_config = self.chain_config_manager.get_chain_by_id(self.current_chain_id)
        if chain_config:
            chain_name = chain_config.get('name', '未知测试链')
            self.log_text.append(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] 已停止测试链 "{chain_name}" 的代币领取')
    
    def start_claiming(self):
        """开始代币领取过程"""
        # 验证是否选择了测试链
        if not hasattr(self, 'current_chain_id') or self.current_chain_id is None:
            QMessageBox.warning(self, '警告', '请先选择测试链')
            return
        
        # 获取测试链配置
        chain_config = self.chain_config_manager.get_chain_by_id(self.current_chain_id)
        if not chain_config:
            QMessageBox.warning(self, '警告', '未找到测试链配置')
            return
        
        # 获取测试链的领取策略
        claim_strategy = chain_config.get('claim_strategy', {})
        amount = claim_strategy.get('amount', 10)
        success_interval = claim_strategy.get('success_interval', 5)
        retry_interval = claim_strategy.get('retry_interval', 1)
        
        # 获取测试链的账号列表
        accounts = chain_config.get('accounts', [])
        if not accounts:
            QMessageBox.warning(self, '警告', '请先添加账号')
            return
        
        # 更新按钮状态
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        
        # 添加日志
        chain_name = chain_config.get('name', '未知测试链')
        self.log_text.append(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] 开始领取{chain_name}代币...')
        
        # 设置当前测试链ID
        self.token_claimer.set_current_chain(self.current_chain_id)
        
        # 启动领取线程
        self.claimer_thread = ClaimerThread(self.token_claimer)
        self.claimer_thread.log_signal.connect(self.add_log)
        self.claimer_thread.record_signal.connect(self.add_record)
        self.claimer_thread.error_signal.connect(self.on_claimer_error)
        self.claimer_thread.finished_signal.connect(self.on_claimer_thread_finished)
        self.claimer_thread.start()
    
    def stop_claiming(self):
        """停止代币领取过程"""
        # 设置停止标志
        self.token_claimer.stop()
        
        # 更新按钮状态
        # 只有当所有账号都未达到最大重试次数时才启用开始按钮
        if not hasattr(self.token_claimer, '_all_accounts_reached_max_retries') or not self.token_claimer._all_accounts_reached_max_retries:
            self.start_button.setEnabled(True)
        else:
            self.start_button.setEnabled(False)
        self.stop_button.setEnabled(False)
        
        # 添加日志
        self.log_text.append(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] 已停止领取代币')
        
    def on_claimer_thread_finished(self):
        """处理领取线程完成事件"""
        # 检查是否所有账号都已达到最大重试次数
        if hasattr(self.token_claimer, '_all_accounts_reached_max_retries') and self.token_claimer._all_accounts_reached_max_retries:
            # 如果所有账号都已达到最大重试次数，禁用开始按钮，启用重置按钮
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(False)
            self.reset_retries_button.setEnabled(True)
            chain_config = self.chain_config_manager.get_chain_by_id(self.current_chain_id)
            if chain_config:
                chain_name = chain_config.get('name', '未知测试链')
                self.log_text.append(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] {chain_name} 的所有账号都已达到最大重试次数，策略已停止。如需重新开始，请重置重试状态。')
        else:
            # 否则启用开始按钮，禁用重置按钮
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.reset_retries_button.setEnabled(False)
    
    def reset_retries_status(self):
        """重置重试状态，允许策略重新开始"""
        if not hasattr(self, 'current_chain_id') or self.current_chain_id is None:
            QMessageBox.warning(self, '警告', '请先选择测试链')
            return
        
        # 调用token_claimer的方法重置重试状态
        if hasattr(self.token_claimer, 'reset_max_retries_status'):
            self.token_claimer.reset_max_retries_status()
            
            # 更新按钮状态
            self.start_button.setEnabled(True)
            self.reset_retries_button.setEnabled(False)
            
            # 添加日志
            chain_config = self.chain_config_manager.get_chain_by_id(self.current_chain_id)
            if chain_config:
                chain_name = chain_config.get('name', '未知测试链')
                self.log_text.append(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] 已重置 {chain_name} 的重试状态，现在可以重新开始策略执行。')
        else:
            QMessageBox.warning(self, '错误', '无法重置重试状态，可能是版本不兼容问题')
    
    def add_log(self, log_message):
        """添加日志信息"""
        self.log_text.append(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] {log_message}')
        # 滚动到底部
        self.log_text.verticalScrollBar().setValue(self.log_text.verticalScrollBar().maximum())
    
    def add_record(self, record):
        """添加领取记录"""
        # 将记录保存到数据库
        self.data_manager.add_claim_record(record)
        # 刷新记录表格
        self.load_claim_records()
    
    def load_claim_records(self, records=None):
        """加载领取记录，可选择性传入记录列表"""
        # 清空表格
        self.records_table.setRowCount(0)
        
        # 获取记录，如果没有传入则从数据库获取
        if records is None:
            records = self.data_manager.get_claim_records()
        
        # 确保records是可迭代的列表
        if not isinstance(records, list):
            records = []
        
        # 添加记录到表格
        for record in records:
            row_position = self.records_table.rowCount()
            self.records_table.insertRow(row_position)
            
            self.records_table.setItem(row_position, 0, QTableWidgetItem(record['timestamp']))
            self.records_table.setItem(row_position, 1, QTableWidgetItem(record['chain']))
            self.records_table.setItem(row_position, 2, QTableWidgetItem(record['address']))
            self.records_table.setItem(row_position, 3, QTableWidgetItem(str(record['amount'])))
            self.records_table.setItem(row_position, 4, QTableWidgetItem(record['status']))
            
            # 添加错误信息列
            error_message = record.get('error_message', '')
            self.records_table.setItem(row_position, 5, QTableWidgetItem(error_message))
    
    def search_records(self):
        """搜索领取记录"""
        # 获取搜索关键词
        search_term = self.search_input.text().strip()
        
        if not search_term:
            # 如果搜索关键词为空，则加载所有记录
            self.load_claim_records()
            return
        
        # 执行搜索
        search_results = self.data_manager.search_records(search_term)
        
        # 显示搜索结果
        self.load_claim_records(search_results)
        
        # 添加到日志
        self.log_text.append(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] 搜索记录完成，找到 {len(search_results)} 条匹配的记录')


class ClaimerThread(QThread):
    """代币领取线程"""
    log_signal = pyqtSignal(str)
    record_signal = pyqtSignal(dict)
    error_signal = pyqtSignal(str)  # 新增错误信号，用于通知主应用程序发生错误
    finished_signal = pyqtSignal()  # 线程完成信号
    
    def __init__(self, token_claimer):
        super().__init__()
        self.token_claimer = token_claimer
        self.token_claimer.log_callback = self.log_signal.emit
        self.token_claimer.record_callback = self.record_signal.emit
    
    def run(self):
        """线程运行函数"""
        try:
            self.token_claimer.start_claiming()
        except Exception as e:
            # 发生错误时，通过错误信号通知主应用程序
            error_message = f'领取过程中发生错误: {str(e)}'
            self.error_signal.emit(error_message)
        finally:
            # 无论成功还是失败，发送线程完成信号
            self.finished_signal.emit()
        

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TokenClaimerApp()
    window.show()
    sys.exit(app.exec_())