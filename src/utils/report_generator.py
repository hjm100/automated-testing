"""
报告生成器
生成HTML格式的测试报告
"""

from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class ReportGenerator:
    """报告生成器类"""
    
    def __init__(self, module_name: str, output_dir: str = "tests/reports", report_base_path: Path = None):
        """
        初始化报告生成器
        
        Args:
            module_name: 模块名称
            output_dir: 输出目录（当 report_base_path 为 None 时使用）
            report_base_path: 报告基础路径（时间戳文件夹），如果提供则使用此路径
        """
        self.module_name = module_name
        
        if report_base_path:
            # 使用提供的报告基础路径（确保与截图在同一文件夹）
            self.report_path = report_base_path
            self.report_path.mkdir(parents=True, exist_ok=True)
        else:
            # 如果没有提供，则创建新的时间戳文件夹
            self.output_dir = Path(output_dir)
            date_str = datetime.now().strftime("%Y%m%d%H%M%S")
            self.report_path = self.output_dir / module_name / date_str
            self.report_path.mkdir(parents=True, exist_ok=True)
    
    def generate_html_report(self, results: List[Dict[str, Any]]) -> str:
        """
        生成HTML格式的测试报告
        
        Args:
            results: 测试结果列表
            
        Returns:
            报告文件路径
        """
        report_file = self.report_path / "report.html"
        
        total = len(results)
        passed = sum(1 for r in results if r['status'] == 'PASSED')
        failed = sum(1 for r in results if r['status'] == 'FAILED')
        errors = sum(1 for r in results if r['status'] == 'ERROR')
        
        # 判断是否为性能压测模块
        is_performance_module = self.module_name == 'performance'
        
        # 根据模块类型设置标题和报告类型
        if is_performance_module:
            report_title = f"性能压测报告 - {self.module_name}"
            page_title = "性能压测报告"
        else:
            report_title = f"SQL注入测试报告 - {self.module_name}"
            page_title = "SQL注入自动化测试报告"
        
        html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{report_title}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #4CAF50;
            padding-bottom: 10px;
        }}
        .summary {{
            display: flex;
            gap: 20px;
            margin: 20px 0;
        }}
        .stat-card {{
            flex: 1;
            padding: 15px;
            border-radius: 5px;
            text-align: center;
        }}
        .total {{ background-color: #e3f2fd; }}
        .passed {{ background-color: #e8f5e9; }}
        .failed {{ background-color: #ffebee; }}
        .error {{ background-color: #fff3e0; }}
        .stat-number {{
            font-size: 32px;
            font-weight: bold;
            margin: 10px 0;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #4CAF50;
            color: white;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
        .status-passed {{
            color: #4CAF50;
            font-weight: bold;
        }}
        .status-failed {{
            color: #f44336;
            font-weight: bold;
        }}
        .status-error {{
            color: #ff9800;
            font-weight: bold;
        }}
        .test-name {{
            font-weight: bold;
            color: #333;
        }}
        .username {{
            font-family: monospace;
            background-color: #f5f5f5;
            padding: 2px 6px;
            border-radius: 3px;
        }}
        .url-link {{
            font-family: monospace;
            color: #1976d2;
            text-decoration: none;
            word-break: break-all;
        }}
        .url-link:hover {{
            text-decoration: underline;
        }}
        .page-title {{
            font-weight: normal;
            color: #666;
            max-width: 300px;
            word-break: break-word;
        }}
        .screenshot {{
            max-width: 300px;
            max-height: 200px;
            cursor: pointer;
            border: 1px solid #ddd;
            border-radius: 4px;
        }}
        .screenshot:hover {{
            border-color: #4CAF50;
        }}
        .screenshot-modal {{
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0,0,0,0.9);
        }}
        .screenshot-modal-content {{
            margin: auto;
            display: block;
            width: 90%;
            max-width: 1200px;
            margin-top: 50px;
        }}
        .close {{
            position: absolute;
            top: 15px;
            right: 35px;
            color: #f1f1f1;
            font-size: 40px;
            font-weight: bold;
            cursor: pointer;
        }}
        .close:hover {{
            color: #bbb;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{page_title} - {self.module_name}</h1>
        <p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <div class="summary">
            <div class="stat-card total">
                <div>总测试数</div>
                <div class="stat-number">{total}</div>
            </div>
            <div class="stat-card passed">
                <div>通过</div>
                <div class="stat-number">{passed}</div>
            </div>
            <div class="stat-card failed">
                <div>失败</div>
                <div class="stat-number">{failed}</div>
            </div>
            <div class="stat-card error">
                <div>错误</div>
                <div class="stat-number">{errors}</div>
            </div>
        </div>
        
        <table>
            <thead>
                <tr>
"""
        
        # 根据模块类型生成不同的表头
        if is_performance_module:
            html_content += """
                    <th>测试名称</th>
                    <th>访问链接</th>
                    <th>页面标题</th>
                    <th>访问状态</th>
                    <th>页面截图</th>
                    <th>消息</th>
                </tr>
            </thead>
            <tbody>
"""
        else:
            html_content += """
                    <th>测试名称</th>
                    <th>用户名输入</th>
                    <th>预期输出</th>
                    <th>状态</th>
                    <th>截图</th>
                    <th>消息</th>
                </tr>
            </thead>
            <tbody>
"""
        
        # 获取日期字符串用于构建相对路径（已包含在 report_path 中）
        
        for result in results:
            status_class = f"status-{result['status'].lower()}"
            screenshot_html = ""
            if result.get('screenshot'):
                screenshot_path = result['screenshot']
                # 截图和报告在同一目录下，截图在 screenshots 子目录
                # 报告在: tests/reports/module/YYYYMMDDhhmmss/report.html
                # 截图在: tests/reports/module/YYYYMMDDhhmmss/screenshots/filename.png
                # 相对路径: screenshots/filename.png
                screenshot_file = Path(screenshot_path)
                
                # 提取文件名
                filename = screenshot_file.name
                
                # 构建相对路径（同一目录下的 screenshots 子目录）
                relative_path = f"screenshots/{filename}"
                screenshot_html = f'<img src="{relative_path}" class="screenshot" onclick="openModal(\'{relative_path}\')" alt="截图">'
            
            # 根据模块类型生成不同的表格行
            if is_performance_module:
                url = result.get('url', '')
                title = result.get('title', '未知')
                html_content += f"""
                <tr>
                    <td class="test-name">{result['test_name']}</td>
                    <td><a href="{url}" target="_blank" class="url-link">{url}</a></td>
                    <td class="page-title">{title}</td>
                    <td class="{status_class}">{result['status']}</td>
                    <td>{screenshot_html}</td>
                    <td>{result['message']}</td>
                </tr>
"""
            else:
                html_content += f"""
                <tr>
                    <td class="test-name">{result['test_name']}</td>
                    <td><span class="username">{result.get('username', '')}</span></td>
                    <td>{result.get('expected_output', '')}</td>
                    <td class="{status_class}">{result['status']}</td>
                    <td>{screenshot_html}</td>
                    <td>{result['message']}</td>
                </tr>
"""
        
        html_content += """
            </tbody>
        </table>
    </div>
    
    <div id="screenshotModal" class="screenshot-modal">
        <span class="close" onclick="closeModal()">&times;</span>
        <img class="screenshot-modal-content" id="modalImage">
    </div>
    
    <script>
        function openModal(imageSrc) {
            var modal = document.getElementById('screenshotModal');
            var modalImg = document.getElementById('modalImage');
            modal.style.display = "block";
            modalImg.src = imageSrc;
        }
        
        function closeModal() {
            var modal = document.getElementById('screenshotModal');
            modal.style.display = "none";
        }
        
        window.onclick = function(event) {
            var modal = document.getElementById('screenshotModal');
            if (event.target == modal) {
                modal.style.display = "none";
            }
        }
    </script>
</body>
</html>
"""
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML测试报告已生成: {report_file}")
        return str(report_file)

