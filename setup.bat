@echo off
REM 项目环境设置脚本（Windows）

echo ==========================================
echo SQL注入测试工具 - 环境设置
echo ==========================================

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 python，请先安装Python 3.7+
    exit /b 1
)

echo ✓ Python版本:
python --version

REM 创建虚拟环境
if not exist ".venv" (
    echo 正在创建虚拟环境...
    python -m venv .venv
    echo ✓ 虚拟环境创建成功
) else (
    echo ✓ 虚拟环境已存在
)

REM 激活虚拟环境
echo 正在激活虚拟环境...
call .venv\Scripts\activate.bat

REM 升级pip
echo 正在升级pip...
python -m pip install --upgrade pip -q

REM 安装依赖
echo 正在安装Python依赖...
pip install -r requirements.txt

REM 安装Playwright浏览器
echo 正在安装Playwright浏览器...
playwright install chromium

echo.
echo ==========================================
echo ✓ 环境设置完成！
echo ==========================================
echo.
echo 使用说明：
echo 1. 激活虚拟环境: .venv\Scripts\activate
echo 2. 运行测试: python test_sql_injection.py
echo 3. 退出虚拟环境: deactivate
echo.

pause

