#!/bin/bash
# 项目环境设置脚本（macOS/Linux）

echo "=========================================="
echo "SQL注入测试工具 - 环境设置"
echo "=========================================="

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3，请先安装Python 3.7+"
    exit 1
fi

echo "✓ Python版本: $(python3 --version)"

# 创建虚拟环境
if [ ! -d ".venv" ]; then
    echo "正在创建虚拟环境..."
    python3 -m venv .venv
    echo "✓ 虚拟环境创建成功"
else
    echo "✓ 虚拟环境已存在"
fi

# 激活虚拟环境
echo "正在激活虚拟环境..."
source .venv/bin/activate

# 升级pip
echo "正在升级pip..."
pip install --upgrade pip -q

# 安装依赖
echo "正在安装Python依赖..."
pip install -r requirements.txt

# 安装Playwright浏览器
echo "正在安装Playwright浏览器..."
playwright install chromium

echo ""
echo "=========================================="
echo "✓ 环境设置完成！"
echo "=========================================="
echo ""
echo "使用说明："
echo "1. 激活虚拟环境: source .venv/bin/activate"
echo "2. 运行测试: python test_sql_injection.py"
echo "3. 退出虚拟环境: deactivate"
echo ""

