#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
区块链测试链代币自动领取工具
主入口文件
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from token_claimer_app import TokenClaimerApp


def main():
    """主函数，启动应用程序"""
    # 确保中文显示正常
    # 设置PyQt5的中文字体支持
    
    # 创建应用程序实例
    app = QApplication(sys.argv)
    
    # 创建并显示主窗口
    window = TokenClaimerApp()
    window.show()
    
    # 运行应用程序的主循环
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()