"""
基础模块类
所有测试模块都应该继承此类
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime
from playwright.async_api import Page
import logging

from ..core.browser_manager import BrowserManager
from ..core.config_loader import ConfigLoader


class BaseModule(ABC):
    """测试模块基类"""
    
    def __init__(self, module_name: str, config_loader: ConfigLoader, browser_manager: BrowserManager):
        """
        初始化模块
        
        Args:
            module_name: 模块名称
            config_loader: 配置加载器
            browser_manager: 浏览器管理器
        """
        self.module_name = module_name
        self.config_loader = config_loader
        self.browser_manager = browser_manager
        self.config = self.config_loader.get_merged_config(module_name)
        self.results: List[Dict[str, Any]] = []
        self.page: Optional[Page] = None
        
        # 获取与主程序相同的logger，确保日志写入同一文件
        self.logger = logging.getLogger(f"test.{module_name}")
        
        # 获取输出目录配置
        output_config = self.config.get('output', {})
        self.base_dir = Path(output_config.get('base_dir', 'tests'))
        reports_dir = self.base_dir / output_config.get('reports_dir', 'reports')
        
        # 生成统一的时间戳，确保报告和截图在同一文件夹下
        date_str = datetime.now().strftime("%Y%m%d%H%M%S")
        # 报告和截图的基础路径（时间戳文件夹）
        self.report_base_path = reports_dir / module_name / date_str
        self.report_base_path.mkdir(parents=True, exist_ok=True)
        
        # 截图保存在报告目录下的 screenshots 子目录
        self.screenshot_path = self.report_base_path / "screenshots"
        self.screenshot_path.mkdir(parents=True, exist_ok=True)
    
    @abstractmethod
    async def setup(self) -> bool:
        """
        模块初始化（如导航到页面等）
        子类必须实现此方法
        
        Returns:
            是否初始化成功
        """
        pass
    
    @abstractmethod
    async def run_test_case(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行单个测试用例
        子类必须实现此方法
        
        Args:
            test_case: 测试用例字典
            
        Returns:
            测试结果字典
        """
        pass
    
    async def cleanup(self):
        """清理资源"""
        if self.page:
            await self.page.close()
            self.page = None
    
    async def take_screenshot(self, test_case_name: str) -> Optional[str]:
        """
        为测试用例截图
        
        Args:
            test_case_name: 测试用例名称
            
        Returns:
            截图文件路径，失败返回None
        """
        if not self.page:
            return None
        
        # 生成截图文件名（文件夹已精确到秒，文件名不需要时间戳）
        safe_name = "".join(c for c in test_case_name if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_name = safe_name.replace(' ', '_')
        screenshot_file = self.screenshot_path / f"{safe_name}.png"
        
        success = await self.browser_manager.take_screenshot(self.page, str(screenshot_file))
        return str(screenshot_file) if success else None
    
    async def run_all_tests(self) -> List[Dict[str, Any]]:
        """
        运行所有测试用例
        
        Returns:
            测试结果列表
        """
        # 获取模块描述
        module_description = self.config.get('module', {}).get('description', self.module_name)
        self.logger.info(f"执行模块: {module_description}")
        
        # 初始化模块
        if not await self.setup():
            self.logger.error(f"模块初始化失败: {self.module_name}")
            return []
        
        try:
            # 获取测试用例
            test_cases_config = self.config.get('test_cases', {})
            
            # 遍历所有测试类别
            total_categories = len(test_cases_config)
            current_category = 0
            
            for category, test_cases in test_cases_config.items():
                current_category += 1
                self.logger.info(f"\n执行测试类别: {category}")
                
                for idx, test_case in enumerate(test_cases, 1):
                    test_name = test_case.get('name', f'测试用例 {idx}')
                    self.logger.info(f"  执行测试用例: {test_name}")
                    
                    result = await self.run_test_case(test_case)
                    self.results.append(result)
                    
                    # 记录测试结果
                    status = result.get('status', 'UNKNOWN')
                    if status == 'PASSED':
                        self.logger.info(f"  ✓ {test_name}: 成功")
                    elif status == 'FAILED':
                        self.logger.warning(f"  ✗ {test_name}: 失败")
                    elif status == 'ERROR':
                        self.logger.error(f"  ! {test_name}: 错误")
                    else:
                        self.logger.warning(f"  ? {test_name}: 未知状态")
                    
                    # 添加短暂延迟，避免请求过快
                    import asyncio
                    await asyncio.sleep(1)
        
        finally:
            await self.cleanup()
        
        return self.results
    
    def get_results(self) -> List[Dict[str, Any]]:
        """获取测试结果"""
        return self.results
    
    def get_report_base_path(self) -> Path:
        """
        获取报告基础路径（时间戳文件夹）
        
        Returns:
            报告基础路径
        """
        return self.report_base_path

