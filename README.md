# TokenClaimer

一款基于Python开发的自动领取区块链测试链代币的工具，支持多公链自动领取，帮助开发者更高效地获取测试代币进行开发测试。

## 🚀 功能特点

- **图形用户界面（GUI）**：使用PyQt5开发的直观界面，操作简单便捷
- **多链支持**：目前支持Solana、Ethereum、Polygon、Avalanche、BSC Testnet和Berachain Bartio测试链
- **配置管理**：灵活设置公钥地址、领取间隔、单次领取数量及失败重试策略
- **自动领取**：后台定时自动执行代币领取操作
- **领取记录**：完整记录所有领取历史，包括时间、公链、地址、数量和状态
- **数据持久化**：使用SQLite数据库存储领取记录和配置信息
- **可扩展性**：易于添加新的区块链支持

## 📋 支持的区块链

| 区块链           | 链ID      | 代币符号 | RPC URL                                    | 测试网浏览器                          |
|----------------|---------|------|-------------------------------------------|----------------------------------|
| Solana         | -       | SOL  | -                                         | https://explorer.solana.com/      |
| Ethereum       | -       | ETH  | -                                         | https://etherscan.io/            |
| Polygon        | -       | MATIC| -                                         | https://polygonscan.com/         |
| Avalanche      | -       | AVAX | -                                         | https://snowtrace.io/            |
| BSC Testnet    | 97      | BNB  | https://data-seed-prebsc-1-s1.binance.org:8545/ | https://testnet.bscscan.com/      |
| Berachain Bartio | 80084  | BERA | https://bartio.rpc.berachain.com          | https://bartio.beratrail.io/      |

## 🛠️ 安装指南

### 前提条件

- Python 3.6 或更高版本
- pip 包管理器

### 安装步骤

1. **克隆项目**
   ```bash
   git clone https://github.com/your-username/token-claimer.git
   cd token-claimer
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **安装特定链SDK（可选）**
   - 如需使用Solana功能，请取消requirements.txt文件中`solana>=0.18.0`这一行的注释，然后重新安装依赖
   - 对于其他链，可能需要额外安装相应的SDK

## 📖 使用说明

### 启动应用

在项目目录下运行以下命令启动应用程序：

```bash
python main.py
```

### 基本操作流程

1. **配置链信息**
   - 在应用中添加或编辑支持的区块链配置
   - 确保RPC URL、链ID等参数正确

2. **添加账户**
   - 输入您的公钥地址
   - 选择要领取的公链
   - 配置领取策略（间隔时间、重试次数等）
   - 保存配置

3. **开始领取**
   - 点击"开始领取"按钮启动自动领取过程
   - 领取过程将在后台持续运行
   - 可以随时点击"停止领取"按钮终止

4. **查看记录**
   - 在"领取记录"标签页查看所有历史记录
   - 每条记录包含时间、公链、地址、数量和状态信息

## ⚙️ 配置说明

### 配置文件位置

配置文件和数据库保存在操作系统的用户目录下：

- **Windows**: `%APPDATA%\TokenClaimer\`
- **macOS/Linux**: `~/.token_claimer/`

### 主要配置项

1. **账户信息**
   - 公钥地址
   - 关联的区块链

2. **领取策略**
   - `retry_interval`: 失败重试间隔（秒，默认3600）
   - `success_interval`: 成功领取后下次领取间隔（秒，默认300）
   - `max_retries`: 最大重试次数（默认3次）

## 🔧 扩展开发

### 添加新的区块链支持

如需扩展支持其他区块链测试网络，请按照以下步骤操作：

1. **添加链配置**
   - 可以通过应用界面添加，或使用`add_new_chains.py`脚本批量添加
   - 确保提供正确的RPC URL、链ID、代币符号等信息

2. **实现领取逻辑**
   - 在`token_claimer.py`文件中，首先在`__init__`方法的`claimers`字典中添加新的映射：
     ```python
     self.claimers = {
         'Solana': self._claim_solana_token,
         'NewChain': self._claim_newchain_token  # 添加新链映射
     }
     ```
   - 然后实现对应的领取函数：
     ```python
     def _claim_newchain_token(self, config):
         # 实现新链的代币领取逻辑
         # 使用适当的SDK或API调用领取功能
         # 返回交易ID或领取结果
         return transaction_id
     ```

3. **更新`_execute_claim`方法**
   - 确保在`_execute_claim`方法中添加对新链的判断条件

## ⚠️ 注意事项

- 确保您的网络连接正常，可以访问对应的区块链测试网络
- 测试链代币通常有领取限制，请合理设置领取间隔时间
- 不同区块链可能有不同的SDK依赖要求，请根据需要安装
- 本工具仅用于测试目的，请勿在生产环境中使用
- 使用前请确保您已了解相关区块链的测试代币领取规则和限制

## 🤝 贡献指南

欢迎提交Issues和Pull Requests来改进这个项目！

## 📝 许可证

[MIT License](LICENSE)

## 🔗 相关链接

- [PyQt5官方文档](https://www.riverbankcomputing.com/static/Docs/PyQt5/)
- [Web3.py官方文档](https://web3py.readthedocs.io/en/stable/)
- [Solana Python SDK文档](https://solana-py.readthedocs.io/en/latest/)