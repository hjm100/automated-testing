# SQL注入自动化测试工具

这是一个基于Python和Playwright的模块化自动化测试框架。

## 功能特性

- ✅ **模块化架构** - 支持扩展多个测试模块
- ✅ **配置分离** - 全局配置和模块配置分离管理
- ✅ **统一命令管理** - 通过主入口统一注册和管理测试模块
- ✅ **截图功能** - 每个测试用例自动保存截图
- ✅ **日志组织** - 按模块和日期自动组织日志文件
- ✅ **无头浏览器** - 使用Playwright进行真实环境测试
- ✅ **详细报告** - 自动生成HTML格式的测试报告

## 项目结构

```
automated-testing/
├── config/                    # 配置文件目录
│   ├── global.yaml           # 全局配置
│   └── modules/              # 模块配置目录
│       └── login.yaml        # 登录模块配置
├── src/                      # 源代码目录
│   ├── core/                 # 核心模块
│   │   ├── browser_manager.py    # 浏览器管理
│   │   ├── config_loader.py      # 配置加载器
│   │   └── logger.py             # 日志管理
│   ├── modules/              # 测试模块
│   │   ├── base_module.py        # 基础模块类
│   │   └── login_module.py       # 登录模块
│   └── utils/                # 工具模块
│       └── report_generator.py   # 报告生成器
├── tests/                    # 测试输出目录
│   ├── reports/              # 测试报告和截图（按模块/日期组织）
│   │   └── login/
│   │       └── YYYYMMDDhhmmss/
│   │           ├── report.html  # 测试报告
│   │           └── screenshots/    # 截图（与报告在同一目录）
│   └── logs/                 # 日志文件（按模块/日期组织）
├── main.py                   # 主入口文件
├── requirements.txt          # Python依赖
└── README.md                 # 说明文档
```

## 安装步骤

### 方式一：使用虚拟环境（推荐）

使用虚拟环境可以避免将依赖安装到全局Python环境，保持项目依赖隔离。

#### 快速安装（使用脚本）

**macOS/Linux:**
```bash
./setup.sh
```

**Windows:**
```cmd
setup.bat
```

脚本会自动创建虚拟环境、安装依赖和Playwright浏览器。

#### 手动安装

#### 1. 创建虚拟环境

**macOS/Linux:**
```bash
python3 -m venv .venv
```

**Windows:**
```bash
python -m venv .venv
```

#### 2. 激活虚拟环境

**macOS/Linux:**
```bash
source .venv/bin/activate
```

**Windows:**
```cmd
.venv\Scripts\activate
```

激活后，命令行提示符前会显示 `(.venv)` 标识。

#### 3. 安装Python依赖

```bash
pip install -r requirements.txt
```

#### 4. 安装Playwright浏览器

```bash
playwright install chromium
```

#### 5. 运行测试

```bash
python main.py login
```

#### 6. 退出虚拟环境（测试完成后）

```bash
deactivate
```

### 方式二：使用全局环境（不推荐）

如果你确定要将依赖安装到全局环境：

```bash
pip install -r requirements.txt
playwright install chromium
```

> **注意**：使用虚拟环境是Python项目的最佳实践，可以避免不同项目之间的依赖冲突。

## 使用方法

### 查看可用模块

```bash
python main.py --list
```

### 运行测试模块

```bash
# 运行登录模块测试
python main.py login
```

### 激活虚拟环境

在运行测试前，确保已激活虚拟环境：

**macOS/Linux:**
```bash
source .venv/bin/activate
```

**Windows:**
```cmd
.venv\Scripts\activate
```

### 退出虚拟环境

测试完成后可以退出虚拟环境：

```bash
deactivate
```

## 配置说明

### 全局配置 (config/global.yaml)

全局配置适用于所有测试模块：

```yaml
# 浏览器配置
browser:
  headless: true      # 是否使用无头模式
  timeout: 30000      # 超时时间（毫秒）
  viewport:
    width: 1920
    height: 1080

# 测试执行配置
test:
  wait_after_action: 2000    # 操作后等待时间（毫秒）
  screenshot_format: "png"   # 截图格式

# 输出配置
output:
  base_dir: "tests"
  screenshots_dir: "screenshots"
  reports_dir: "reports"
  logs_dir: "logs"

# 日志配置
logging:
  level: "INFO"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  console_output: true
```

### 模块配置 (config/modules/login.yaml)

每个模块有独立的配置文件：

```yaml
# 模块基本信息
module:
  name: "login"
  description: "登录页面SQL注入测试模块"

# 页面配置
page:
  url: "https://example.com/login"  # 登录页面URL

# 元素选择器
selectors:
  username: "input[name='username']"      # 用户名输入框
  password: "input[name='password']"      # 密码输入框
  login_button: "button[type='submit']"  # 登录按钮
  error_message: ".error-message"         # 错误信息选择器

# 测试用例配置
test_cases:
  logical_test:
    - name: "测试用例名称"
      username: "SQL注入payload"
      password: "测试密码"
      expected_output: "预期响应文本"
```

## 测试用例类型

登录模块包含以下SQL注入测试类型：

1. **逻辑测试** - OR条件注入
2. **简单注入测试** - 单引号注释注入
3. **联合查询测试** - UNION SELECT注入
4. **基于时间的盲注** - SLEEP函数延迟注入
5. **布尔型盲注** - 基于条件判断的盲注
6. **报错注入** - 通过错误信息提取数据

## 输出文件组织

所有输出文件按模块名称和日期自动组织。**截图和报告保存在同一目录下**，方便将 `tests/reports` 当作站点访问：

```
tests/
├── reports/                  # 报告和截图目录（可作为站点访问）
│   └── login/
│       └── 20240101/          # 按日期组织
│           ├── report_login_120000.html  # 测试报告
│           └── screenshots/              # 截图子目录
│               ├── test_case_1_120000.png
│               └── test_case_2_120100.png
└── logs/                     # 日志文件
    └── login/
        └── 20240101/
            └── login_120000.log
```

### 作为站点访问

你可以将 `tests/reports` 目录配置为 Web 服务器根目录，通过浏览器直接访问测试报告和截图：

```bash
# 使用 Python 简单 HTTP 服务器
cd tests/reports
python -m http.server 8000

# 然后访问 http://localhost:8000/login/20240101/report_login_120000.html
```

## 选择器配置指南

### 常见选择器类型

1. **ID选择器**
   ```yaml
   username: "#username"
   ```

2. **Name属性选择器**
   ```yaml
   username: "input[name='username']"
   ```

3. **Class选择器**
   ```yaml
   username: ".username-input"
   ```

4. **CSS选择器**
   ```yaml
   username: "body > div > form > input"
   ```

5. **XPath选择器**（Playwright支持）
   ```yaml
   username: "xpath=//input[@id='username']"
   ```

### 如何找到正确的选择器

1. 打开目标登录页面
2. 按F12打开开发者工具
3. 使用元素选择器工具点击目标元素
4. 在Elements面板中查看元素的属性
5. 根据元素的id、name、class等属性编写选择器

## 扩展新模块

### 1. 创建模块配置文件

在 `config/modules/` 目录下创建新的配置文件，例如 `register.yaml`：

```yaml
module:
  name: "register"
  description: "注册页面测试模块"

page:
  url: "https://example.com/register"

selectors:
  username: "input[name='username']"
  email: "input[name='email']"
  submit_button: "button[type='submit']"
  error_message: ".error-message"

test_cases:
  # 你的测试用例
```

### 2. 创建模块类

在 `src/modules/` 目录下创建新的模块类，例如 `register_module.py`：

```python
from .base_module import BaseModule

class RegisterModule(BaseModule):
    def __init__(self, config_loader, browser_manager):
        super().__init__("register", config_loader, browser_manager)
    
    async def setup(self) -> bool:
        # 实现模块初始化逻辑
        pass
    
    async def run_test_case(self, test_case):
        # 实现测试用例执行逻辑
        pass
```

### 3. 注册模块

在 `main.py` 的 `MODULE_REGISTRY` 中注册新模块：

```python
MODULE_REGISTRY = {
    'login': {
        'class': LoginModule,
        'description': '登录页面SQL注入测试模块'
    },
    'register': {
        'class': RegisterModule,
        'description': '注册页面测试模块'
    }
}
```

### 4. 运行新模块

```bash
python main.py register
```

## 注意事项

1. **合法使用** - 此工具仅用于测试您拥有或已获得授权的系统
2. **测试环境** - 建议在测试环境中使用，避免影响生产环境
3. **网络连接** - 确保能够访问目标URL
4. **选择器准确性** - 确保配置的选择器能够正确找到页面元素
5. **错误信息选择器** - 必须正确配置错误信息选择器，否则无法验证测试结果
6. **页面访问优化** - 每个模块只访问一次页面，所有测试用例在同一页面执行

## 故障排除

### 问题：无法找到页面元素

**解决方案**：
- 检查选择器是否正确
- 确认页面已完全加载
- 增加timeout时间
- 使用headless=false模式查看实际页面

### 问题：测试报告显示所有测试失败

**解决方案**：
- 检查错误信息选择器是否正确配置
- 检查预期输出文本是否与实际响应匹配
- 查看日志文件获取详细错误信息
- 确认登录页面URL是否正确

### 问题：浏览器启动失败

**解决方案**：
- 确保已安装Playwright浏览器：`playwright install chromium`
- 检查系统是否支持无头浏览器模式

### 问题：截图保存失败

**解决方案**：
- 检查截图目录权限
- 确认磁盘空间充足
- 查看日志文件获取详细错误信息

## 技术栈

- **Python 3.7+**
- **Playwright** - 现代浏览器自动化框架
- **PyYAML** - YAML配置文件解析

## 许可证

本项目仅供学习和合法测试使用。
