"""
登录模块
实现登录页面的SQL注入测试
"""

from typing import Dict, Any, Optional
from datetime import datetime
from playwright.async_api import Page
import logging
import asyncio

from .base_module import BaseModule


class LoginModule(BaseModule):
    """登录测试模块"""
    
    def __init__(self, config_loader, browser_manager):
        """初始化登录模块"""
        super().__init__("login", config_loader, browser_manager)
        self.page_config = self.config.get('page', {})
        self.selectors = self.config.get('selectors', {})
        self.test_config = self.config.get('test', {})
    
    async def setup(self) -> bool:
        """
        初始化登录模块
        只访问一次登录页面
        
        Returns:
            是否初始化成功
        """
        try:
            self.logger.info("=" * 60)
            self.logger.info("开始初始化登录模块")
            self.logger.info("=" * 60)
            
            # 创建页面
            self.logger.info("正在创建浏览器页面...")
            self.page = await self.browser_manager.new_page()
            self.logger.info("✓ 浏览器页面创建成功")
            
            # 导航到登录页面（只访问一次）
            url = self.page_config.get('url')
            if not url:
                self.logger.error("✗ 登录页面URL未配置")
                return False
            
            self.logger.info(f"正在导航到登录页面: {url}")
            success = await self.browser_manager.navigate_to(self.page, url)
            if not success:
                self.logger.error("✗ 登录页面导航失败")
                return False
            
            self.logger.info("✓ 登录页面加载成功")
            self.logger.info("=" * 60)
            return True
        
        except Exception as e:
            self.logger.error(f"✗ 模块初始化失败: {e}", exc_info=True)
            return False
    
    async def run_test_case(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行单个测试用例
        
        Args:
            test_case: 测试用例字典
            
        Returns:
            测试结果字典
        """
        test_name = test_case.get('name', '未知测试')
        username = test_case.get('username', '')
        password = test_case.get('password', '')
        expected_output = test_case.get('expected_output', '')
        
        self.logger.info("-" * 60)
        self.logger.info(f"开始执行测试: {test_name}")
        self.logger.info(f"测试输入:")
        self.logger.info(f"  - 用户名: {username}")
        self.logger.info(f"  - 密码: {'*' * len(password) if password else '(空)'}")
        self.logger.info(f"  - 预期输出: {expected_output}")
        
        result = {
            'test_name': test_name,
            'username': username,
            'password': password,
            'expected_output': expected_output,
            'status': 'FAILED',
            'message': '',
            'screenshot': None,
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            if not self.page:
                result['message'] = '页面未初始化'
                self.logger.error("✗ 页面未初始化")
                return result
            
            # 清空表单
            self.logger.info("步骤 1/5: 清空表单...")
            await self._clear_form()
            self.logger.info("✓ 表单已清空")
            
            # 填写用户名
            self.logger.info("步骤 2/5: 填写用户名...")
            username_selector = self.selectors.get('username')
            if username_selector:
                await self.page.fill(username_selector, username)
                self.logger.info(f"✓ 已填写用户名: {username}")
            else:
                self.logger.warning("⚠ 用户名选择器未配置")
            
            # 填写密码
            self.logger.info("步骤 3/5: 填写密码...")
            password_selector = self.selectors.get('password')
            if password_selector:
                await self.page.fill(password_selector, password)
                self.logger.info("✓ 已填写密码")
            else:
                self.logger.warning("⚠ 密码选择器未配置")
            
            # 提交表单
            self.logger.info("步骤 4/5: 提交登录表单...")
            login_button_selector = self.selectors.get('login_button')
            if login_button_selector:
                await self.page.click(login_button_selector)
                self.logger.info("✓ 已点击登录按钮")
                
                # 等待页面响应
                wait_time = self.test_config.get('wait_after_action', 2000)
                self.logger.info(f"等待页面响应 ({wait_time}ms)...")
                await asyncio.sleep(wait_time / 1000)
                
                # 等待页面加载
                try:
                    await self.page.wait_for_load_state('networkidle', timeout=5000)
                    self.logger.info("✓ 页面加载完成")
                except Exception as e:
                    self.logger.debug(f"页面加载状态检查超时（继续执行）: {e}")
            else:
                self.logger.warning("⚠ 登录按钮选择器未配置")
            
            # 截图
            self.logger.info("步骤 5/5: 保存截图...")
            screenshot_path = await self.take_screenshot(test_name)
            result['screenshot'] = screenshot_path
            if screenshot_path:
                self.logger.info(f"✓ 截图已保存: {screenshot_path}")
            else:
                self.logger.warning("⚠ 截图保存失败")
            
            # 检查错误信息
            self.logger.info("验证测试结果...")
            error_message = await self._get_error_message()
            self.logger.info(f"获取到的错误信息: {error_message[:100] if error_message else '(无)'}")
            
            if expected_output:
                # 包含匹配：只要 error_message 中包含 expected_output 的文案即可通过
                # 去除空白字符进行匹配，使匹配更灵活
                expected_clean = expected_output.strip()
                error_clean = error_message.strip() if error_message else ""
                
                if expected_clean and expected_clean in error_clean:
                    result['status'] = 'PASSED'
                    result['message'] = error_message if error_message else '测试通过'
                    self.logger.info(f"✓ 测试通过: {test_name}")
                else:
                    result['status'] = 'FAILED'
                    result['message'] = f'测试失败：页面响应不匹配预期输出。实际响应: {error_message[:200] if error_message else "(无)"}...'
                    self.logger.warning(f"✗ 测试失败: {test_name}")
                    self.logger.warning(f"  预期包含: {expected_output}")
                    self.logger.warning(f"  实际内容: {error_message[:200] if error_message else '(无)'}")
            else:
                # 如果没有预期输出，只要有错误信息就认为通过
                if error_message:
                    result['status'] = 'PASSED'
                    result['message'] = f'测试通过：检测到错误信息 "{error_message}"'
                    self.logger.info(f"✓ 测试通过: {test_name} (检测到错误信息)")
                else:
                    result['status'] = 'FAILED'
                    result['message'] = '测试失败：未检测到错误信息'
                    self.logger.warning(f"✗ 测试失败: {test_name} (未检测到错误信息)")
        
        except Exception as e:
            result['status'] = 'ERROR'
            result['message'] = f'测试执行出错: {str(e)}'
            self.logger.error(f"✗ 测试执行出错 {test_name}: {e}", exc_info=True)
        
        self.logger.info("-" * 60)
        return result
    
    async def _clear_form(self):
        """清空表单"""
        try:
            username_selector = self.selectors.get('username')
            password_selector = self.selectors.get('password')
            
            if username_selector:
                await self.page.fill(username_selector, '')
                self.logger.debug("已清空用户名输入框")
            if password_selector:
                await self.page.fill(password_selector, '')
                self.logger.debug("已清空密码输入框")
        except Exception as e:
            self.logger.warning(f"清空表单失败: {e}")
    
    async def _get_error_message(self) -> str:
        """
        获取错误信息
        
        Returns:
            错误信息文本
        """
        try:
            error_selector = self.selectors.get('error_message')
            if not error_selector:
                # 如果没有配置错误信息选择器，尝试获取整个页面文本
                self.logger.debug("错误信息选择器未配置，尝试获取整个页面文本")
                content = await self.page.text_content('body')
                return content if content else ""
            
            self.logger.debug(f"使用错误信息选择器: {error_selector}")
            
            # 等待错误信息元素出现
            try:
                await self.page.wait_for_selector(error_selector, timeout=3000)
                self.logger.debug("错误信息元素已出现")
            except Exception as e:
                self.logger.debug(f"等待错误信息元素超时（可能不存在）: {e}")
            
            # 获取错误信息文本
            error_element = await self.page.query_selector(error_selector)
            if error_element:
                text = await error_element.text_content()
                result = text.strip() if text else ""
                self.logger.debug(f"获取到错误信息: {result[:50] if result else '(空)'}")
                return result
            
            self.logger.debug("未找到错误信息元素")
            return ""
        
        except Exception as e:
            self.logger.warning(f"获取错误信息失败: {e}")
            return ""

