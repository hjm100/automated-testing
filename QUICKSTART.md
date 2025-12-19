# 快速开始指南

## 1. 环境设置

```bash
# macOS/Linux
./setup.sh

# Windows
setup.bat
```

## 2. 配置修改

编辑 `config/modules/login.yaml`，修改以下配置：

```yaml
page:
  url: "你的登录页面URL"

selectors:
  username: "你的用户名选择器"
  password: "你的密码选择器"
  login_button: "你的登录按钮选择器"
  error_message: "你的错误信息选择器"  # 重要：必须配置
```

## 3. 运行测试

```bash
# 激活虚拟环境
source .venv/bin/activate  # macOS/Linux
# 或
.venv\Scripts\activate     # Windows

# 运行登录模块测试
python main.py login

# 查看可用模块
python main.py --list
```

## 4. 查看结果

测试完成后，结果文件会保存在：

- **截图**: `tests/screenshots/login/YYYYMMDD/`
- **报告**: `tests/reports/login/YYYYMMDD/report_*.html`
- **日志**: `tests/logs/login/YYYYMMDD/*.log`

打开HTML报告文件即可查看详细的测试结果和截图。

## 主要改进

1. ✅ **只访问一次页面** - 所有测试用例在同一页面执行，提高效率
2. ✅ **错误信息选择器** - 通过配置的选择器获取错误信息
3. ✅ **自动截图** - 每个测试用例执行后自动保存截图
4. ✅ **日志组织** - 按模块和日期自动组织日志文件
5. ✅ **模块化架构** - 支持轻松扩展新模块
6. ✅ **统一命令管理** - 通过 `main.py` 统一管理所有模块

