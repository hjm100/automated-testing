"""
主入口文件
统一注册和管理测试模块命令
"""

import asyncio
import argparse
import sys
from pathlib import Path

from src.core.config_loader import ConfigLoader
from src.core.browser_manager import BrowserManager
from src.core.logger import setup_logger
from src.modules.login_module import LoginModule
from src.modules.performance_module import PerformanceModule
from src.utils.report_generator import ReportGenerator


# 模块注册表
MODULE_REGISTRY = {
    'login': {
        'class': LoginModule,
        'description': '登录页面SQL注入测试模块'
    },
    'performance': {
        'class': PerformanceModule,
        'description': '结构化页面详情网站性能压测模块'
    }
    # 未来可以在这里添加更多模块
    # 'register': {
    #     'class': RegisterModule,
    #     'description': '注册页面测试模块'
    # }
}


class TestRunner:
    """测试运行器"""
    
    def __init__(self):
        """初始化测试运行器"""
        self.config_loader = ConfigLoader()
        self.config_loader.load_global_config()
        self.global_config = self.config_loader.get_global_config()
        
        # 初始化浏览器管理器
        browser_config = self.global_config.get('browser', {})
        self.browser_manager = BrowserManager(
            headless=browser_config.get('headless', True),
            timeout=browser_config.get('timeout', 30000),
            viewport=browser_config.get('viewport', {"width": 1920, "height": 1080})
        )
    
    async def run_module(self, module_name: str):
        """
        运行指定模块的测试
        
        Args:
            module_name: 模块名称
        """
        if module_name not in MODULE_REGISTRY:
            print(f"错误: 未找到模块 '{module_name}'")
            print(f"可用模块: {', '.join(MODULE_REGISTRY.keys())}")
            return
        
        # 设置日志
        logging_config = self.global_config.get('logging', {})
        logger = setup_logger(
            module_name=module_name,
            log_dir=f"{self.global_config.get('output', {}).get('base_dir', 'tests')}/{self.global_config.get('output', {}).get('logs_dir', 'logs')}",
            level=logging_config.get('level', 'INFO'),
            format_str=logging_config.get('format'),
            console_output=logging_config.get('console_output', True)
        )
        
        logger.info("=" * 60)
        logger.info(f"开始执行模块测试: {module_name}")
        logger.info("=" * 60)
        
        try:
            # 启动浏览器
            await self.browser_manager.start()
            
            # 创建模块实例
            module_class = MODULE_REGISTRY[module_name]['class']
            module = module_class(self.config_loader, self.browser_manager)
            
            # 运行测试
            results = await module.run_all_tests()
            
            # 生成报告
            if results:
                # 使用模块的报告基础路径，确保报告和截图在同一时间戳文件夹下
                report_base_path = module.get_report_base_path()
                report_generator = ReportGenerator(
                    module_name=module_name,
                    report_base_path=report_base_path
                )
                report_file = report_generator.generate_html_report(results)
                
                # 输出统计信息
                total = len(results)
                passed = sum(1 for r in results if r['status'] == 'PASSED')
                failed = sum(1 for r in results if r['status'] == 'FAILED')
                errors = sum(1 for r in results if r['status'] == 'ERROR')
                
                logger.info("\n" + "=" * 60)
                logger.info("测试执行完成")
                logger.info("=" * 60)
                logger.info(f"总测试数: {total}")
                logger.info(f"通过: {passed}")
                logger.info(f"失败: {failed}")
                logger.info(f"错误: {errors}")
                logger.info("=" * 60)
                logger.info(f"测试报告: {report_file}")
                logger.info("=" * 60)
                
                print(f"\n✓ 测试完成！报告已生成: {report_file}")
            else:
                logger.warning("没有测试结果")
                print("⚠ 没有测试结果")
        
        except Exception as e:
            logger.error(f"测试执行失败: {e}", exc_info=True)
            print(f"✗ 测试执行失败: {e}")
        
        finally:
            # 关闭浏览器
            await self.browser_manager.stop()
    
    def list_modules(self):
        """列出所有可用模块"""
        print("\n可用测试模块:")
        print("-" * 60)
        for name, info in MODULE_REGISTRY.items():
            print(f"  {name:15} - {info['description']}")
        print("-" * 60)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='SQL注入自动化测试工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py login          # 运行登录模块测试
  python main.py --list         # 列出所有可用模块
        """
    )
    
    parser.add_argument(
        'module',
        nargs='?',
        help='要运行的测试模块名称'
    )
    
    parser.add_argument(
        '--list',
        action='store_true',
        help='列出所有可用模块'
    )
    
    args = parser.parse_args()
    
    if args.list:
        runner = TestRunner()
        runner.list_modules()
        return
    
    if not args.module:
        parser.print_help()
        print("\n错误: 请指定要运行的模块名称")
        print("使用 'python main.py --list' 查看可用模块")
        sys.exit(1)
    
    runner = TestRunner()
    asyncio.run(runner.run_module(args.module))


if __name__ == "__main__":
    main()

