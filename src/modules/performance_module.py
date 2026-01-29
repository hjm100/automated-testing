"""
性能压测模块
实现结构化页面详情网站的性能压测
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from playwright.async_api import Page
import logging
import asyncio
import random

from .base_module import BaseModule


class PerformanceModule(BaseModule):
    """性能压测模块"""
    
    def __init__(self, config_loader, browser_manager):
        """初始化性能压测模块"""
        super().__init__("performance", config_loader, browser_manager)
        self.page_config = self.config.get('page', {})
        self.performance_config = self.config.get('performance', {})
        self.url_template = self.page_config.get('url_template', '')
        self.id_generator_config = self.page_config.get('id_generator', {})
        self.total_requests = self.performance_config.get('total_requests', 5000)
        self.concurrent_tabs = self.performance_config.get('concurrent_tabs', 5)
        self.page_load_timeout = self.performance_config.get('page_load_timeout', 30000)
        self.wait_for_data_display = self.performance_config.get('wait_for_data_display', 3000)
        self.wait_for_network_idle = self.performance_config.get('wait_for_network_idle', True)
    
    def _generate_random_id(self) -> str:
        """
        生成随机ID
        
        Returns:
            随机生成的ID字符串
        """
        length = self.id_generator_config.get('length', 24)
        charset = self.id_generator_config.get('charset', 'abcdefghijklmnopqrstuvwxyz0123456789')
        return ''.join(random.choice(charset) for _ in range(length))
    
    def _generate_url(self) -> str:
        """
        生成随机URL
        
        Returns:
            完整的URL
        """
        random_id = self._generate_random_id()
        return self.url_template.format(id=random_id)
    
    async def setup(self) -> bool:
        """
        初始化性能压测模块
        
        Returns:
            是否初始化成功
        """
        try:
            self.logger.info("=" * 60)
            self.logger.info("开始初始化性能压测模块")
            self.logger.info("=" * 60)
            
            if not self.url_template:
                self.logger.error("✗ URL模板未配置")
                return False
            
            if '{id}' not in self.url_template:
                self.logger.error("✗ URL模板中未找到 {id} 占位符")
                return False
            
            self.logger.info(f"✓ URL模板: {self.url_template}")
            self.logger.info(f"✓ 总访问数量: {self.total_requests}")
            self.logger.info(f"✓ 并发标签页数: {self.concurrent_tabs}")
            requests_per_tab = (self.total_requests + self.concurrent_tabs - 1) // self.concurrent_tabs
            self.logger.info(f"✓ 每个标签页访问数量: {requests_per_tab}")
            self.logger.info("=" * 60)
            return True
        
        except Exception as e:
            self.logger.error(f"✗ 模块初始化失败: {e}", exc_info=True)
            return False
    
    async def run_test_case(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行单个测试用例（访问单个页面）
        
        Args:
            test_case: 测试用例字典，包含 url
            
        Returns:
            测试结果字典
        """
        url = test_case.get('url', '')
        test_name = test_case.get('name', f'压测 - {url}')
        
        result = {
            'test_name': test_name,
            'url': url,
            'title': '',
            'status': 'FAILED',
            'message': '',
            'screenshot': None,
            'timestamp': datetime.now().isoformat()
        }
        
        page: Optional[Page] = None
        
        try:
            # 创建新页面
            page = await self.browser_manager.new_page()
            
            # 访问URL
            self.logger.info(f"正在访问: {url}")
            success = await self.browser_manager.navigate_to(page, url)
            
            if not success:
                result['status'] = 'ERROR'
                result['message'] = '页面导航失败'
                self.logger.error(f"✗ 页面导航失败: {url}")
                return result
            
            # 等待页面数据展示
            if self.wait_for_data_display > 0:
                self.logger.info(f"等待页面数据展示 ({self.wait_for_data_display}ms)...")
                await asyncio.sleep(self.wait_for_data_display / 1000)
            
            # 等待网络空闲（如果需要）
            if self.wait_for_network_idle:
                try:
                    await page.wait_for_load_state('networkidle', timeout=5000)
                    self.logger.debug("✓ 网络已空闲")
                except Exception as e:
                    self.logger.debug(f"等待网络空闲超时（继续执行）: {e}")
            
            # 获取页面标题
            try:
                title = await page.title()
                result['title'] = title
                self.logger.info(f"✓ 页面标题: {title}")
            except Exception as e:
                self.logger.warning(f"获取页面标题失败: {e}")
                result['title'] = '未知'
            
            # 截图
            safe_name = "".join(c for c in url.split('/')[-1] if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_name = safe_name.replace(' ', '_')
            if not safe_name:
                safe_name = f"page_{datetime.now().strftime('%H%M%S')}"
            
            screenshot_file = self.screenshot_path / f"{safe_name}.png"
            success = await self.browser_manager.take_screenshot(page, str(screenshot_file))
            
            if success:
                result['screenshot'] = str(screenshot_file)
                self.logger.info(f"✓ 截图已保存: {screenshot_file}")
            else:
                self.logger.warning("⚠ 截图保存失败")
            
            # 检查页面状态
            try:
                # 检查页面是否有内容
                body_text = await page.text_content('body')
                if body_text and len(body_text.strip()) > 0:
                    result['status'] = 'PASSED'
                    result['message'] = '页面加载成功'
                    self.logger.info(f"✓ 页面加载成功: {url}")
                else:
                    result['status'] = 'FAILED'
                    result['message'] = '页面内容为空'
                    self.logger.warning(f"⚠ 页面内容为空: {url}")
            except Exception as e:
                result['status'] = 'ERROR'
                result['message'] = f'检查页面状态失败: {str(e)}'
                self.logger.error(f"✗ 检查页面状态失败: {e}")
        
        except Exception as e:
            result['status'] = 'ERROR'
            result['message'] = f'测试执行出错: {str(e)}'
            self.logger.error(f"✗ 测试执行出错 {test_name}: {e}", exc_info=True)
        
        finally:
            # 关闭页面
            if page:
                await page.close()
        
        return result
    
    async def run_tab_tests(self, tab_index: int, requests_count: int) -> List[Dict[str, Any]]:
        """
        在单个标签页中运行多个测试用例
        
        Args:
            tab_index: 标签页索引（从0开始）
            requests_count: 该标签页需要访问的链接数量
            
        Returns:
            该标签页的测试结果列表
        """
        tab_results = []
        
        for i in range(requests_count):
            url = self._generate_url()
            test_case = {
                'name': f'标签页{tab_index + 1} - 请求{i + 1}',
                'url': url
            }
            
            result = await self.run_test_case(test_case)
            tab_results.append(result)
            
            # 记录进度
            if (i + 1) % 100 == 0 or (i + 1) == requests_count:
                self.logger.info(f"标签页{tab_index + 1} 进度: {i + 1}/{requests_count}")
        
        return tab_results
    
    async def run_all_tests(self) -> List[Dict[str, Any]]:
        """
        运行所有压测用例（并发访问多个页面）
        将总访问数量分配到多个标签页中并发执行
        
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
            # 计算每个标签页需要访问的链接数量
            base_requests_per_tab = self.total_requests // self.concurrent_tabs
            remainder = self.total_requests % self.concurrent_tabs
            
            self.logger.info("\n" + "=" * 60)
            self.logger.info("压测配置信息")
            self.logger.info("=" * 60)
            self.logger.info(f"总访问数量: {self.total_requests}")
            self.logger.info(f"并发标签页数: {self.concurrent_tabs}")
            self.logger.info(f"基础每个标签页访问数量: {base_requests_per_tab}")
            if remainder > 0:
                self.logger.info(f"前 {remainder} 个标签页额外访问 1 个链接")
            self.logger.info("=" * 60)
            
            # 创建并发任务：每个标签页访问指定数量的链接
            # 前 remainder 个标签页访问 base_requests_per_tab + 1 个链接
            # 其余标签页访问 base_requests_per_tab 个链接
            self.logger.info(f"\n开始并发执行压测，{self.concurrent_tabs} 个标签页同时工作...")
            tasks = []
            for i in range(self.concurrent_tabs):
                if i < remainder:
                    requests_count = base_requests_per_tab + 1
                else:
                    requests_count = base_requests_per_tab
                tasks.append(self.run_tab_tests(tab_index=i, requests_count=requests_count))
            
            # 等待所有标签页完成
            all_tab_results = await asyncio.gather(*tasks)
            
            # 合并所有标签页的结果
            self.results = []
            for tab_results in all_tab_results:
                self.results.extend(tab_results)
            
            # 统计结果
            passed = sum(1 for r in self.results if r['status'] == 'PASSED')
            failed = sum(1 for r in self.results if r['status'] == 'FAILED')
            errors = sum(1 for r in self.results if r['status'] == 'ERROR')
            
            self.logger.info("\n" + "=" * 60)
            self.logger.info("压测执行完成")
            self.logger.info("=" * 60)
            self.logger.info(f"总测试数: {len(self.results)}")
            self.logger.info(f"成功: {passed}")
            self.logger.info(f"失败: {failed}")
            self.logger.info(f"错误: {errors}")
            self.logger.info("=" * 60)
        
        finally:
            # 注意：性能压测模块不需要清理单个页面，因为每个测试用例都会自己创建和关闭页面
            pass
        
        return self.results
