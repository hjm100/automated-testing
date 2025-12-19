"""
浏览器管理器
负责管理Playwright浏览器的生命周期
"""

from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class BrowserManager:
    """浏览器管理器类"""
    
    def __init__(self, headless: bool = True, timeout: int = 30000, viewport: Optional[dict] = None):
        """
        初始化浏览器管理器
        
        Args:
            headless: 是否使用无头模式
            timeout: 超时时间（毫秒）
            viewport: 视口大小 {"width": 1920, "height": 1080}
        """
        self.headless = headless
        self.timeout = timeout
        self.viewport = viewport or {"width": 1920, "height": 1080}
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
    
    async def start(self):
        """启动浏览器"""
        if self.browser is None:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(headless=self.headless)
            self.context = await self.browser.new_context(
                viewport=self.viewport,
                locale="zh-CN"  # 设置浏览器语言为中文
            )
            logger.info("浏览器启动成功")
    
    async def stop(self):
        """停止浏览器"""
        if self.context:
            await self.context.close()
            self.context = None
        if self.browser:
            await self.browser.close()
            self.browser = None
        if self.playwright:
            await self.playwright.stop()
            self.playwright = None
        logger.info("浏览器已关闭")
    
    async def new_page(self) -> Page:
        """
        创建新页面
        
        Returns:
            Page对象
        """
        if self.context is None:
            await self.start()
        return await self.context.new_page()
    
    async def navigate_to(self, page: Page, url: str) -> bool:
        """
        导航到指定URL
        
        Args:
            page: Page对象
            url: 目标URL
            
        Returns:
            是否成功导航
        """
        try:
            logger.info(f"正在访问: {url}")
            await page.goto(url, wait_until='networkidle', timeout=self.timeout)
            await page.wait_for_load_state('domcontentloaded')
            return True
        except Exception as e:
            logger.error(f"导航失败: {e}")
            return False
    
    async def take_screenshot(self, page: Page, file_path: str, full_page: bool = False) -> bool:
        """
        截图
        
        Args:
            page: Page对象
            file_path: 保存路径
            full_page: 是否截取整页
            
        Returns:
            是否成功截图
        """
        try:
            await page.screenshot(path=file_path, full_page=full_page)
            logger.debug(f"截图已保存: {file_path}")
            return True
        except Exception as e:
            logger.error(f"截图失败: {e}")
            return False

