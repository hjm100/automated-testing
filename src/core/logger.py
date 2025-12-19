"""
日志管理模块
支持按模块和日期组织日志文件
"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Optional


def setup_logger(
    module_name: str,
    log_dir: str = "tests/logs",
    level: str = "INFO",
    format_str: Optional[str] = None,
    console_output: bool = True
) -> logging.Logger:
    """
    设置日志记录器
    
    Args:
        module_name: 模块名称
        log_dir: 日志目录
        level: 日志级别
        format_str: 日志格式
        console_output: 是否输出到控制台
        
    Returns:
        配置好的日志记录器
    """
    # 创建日志目录（按模块名称和日期时间，精确到秒）
    date_str = datetime.now().strftime("%Y%m%d%H%M%S")
    log_path = Path(log_dir) / module_name / date_str
    log_path.mkdir(parents=True, exist_ok=True)
    
    # 日志文件名（文件夹已精确到秒，文件名不需要时间戳）
    log_file = log_path / f"{module_name}.log"
    
    # 默认日志格式
    if format_str is None:
        format_str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # 创建日志记录器
    logger = logging.getLogger(f"test.{module_name}")
    logger.setLevel(getattr(logging, level.upper()))
    
    # 清除已有的处理器
    logger.handlers.clear()
    
    # 文件处理器
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(getattr(logging, level.upper()))
    file_formatter = logging.Formatter(format_str)
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # 控制台处理器
    if console_output:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, level.upper()))
        console_formatter = logging.Formatter(format_str)
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
    
    return logger

