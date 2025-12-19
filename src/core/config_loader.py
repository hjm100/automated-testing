"""
配置加载器
负责加载全局配置和模块配置
"""

import yaml
from pathlib import Path
from typing import Dict, Any, Optional


class ConfigLoader:
    """配置加载器类"""
    
    def __init__(self, config_dir: str = "config"):
        """
        初始化配置加载器
        
        Args:
            config_dir: 配置文件目录
        """
        self.config_dir = Path(config_dir)
        self.global_config: Dict[str, Any] = {}
        self.module_configs: Dict[str, Dict[str, Any]] = {}
    
    def load_global_config(self) -> Dict[str, Any]:
        """
        加载全局配置
        
        Returns:
            全局配置字典
        """
        global_config_path = self.config_dir / "global.yaml"
        
        if not global_config_path.exists():
            raise FileNotFoundError(f"全局配置文件不存在: {global_config_path}")
        
        with open(global_config_path, 'r', encoding='utf-8') as f:
            self.global_config = yaml.safe_load(f)
        
        return self.global_config
    
    def load_module_config(self, module_name: str) -> Dict[str, Any]:
        """
        加载指定模块的配置
        
        Args:
            module_name: 模块名称
            
        Returns:
            模块配置字典
        """
        if module_name in self.module_configs:
            return self.module_configs[module_name]
        
        module_config_path = self.config_dir / "modules" / f"{module_name}.yaml"
        
        if not module_config_path.exists():
            raise FileNotFoundError(f"模块配置文件不存在: {module_config_path}")
        
        with open(module_config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        self.module_configs[module_name] = config
        return config
    
    def get_global_config(self) -> Dict[str, Any]:
        """获取全局配置"""
        if not self.global_config:
            self.load_global_config()
        return self.global_config
    
    def get_module_config(self, module_name: str) -> Dict[str, Any]:
        """获取模块配置"""
        return self.load_module_config(module_name)
    
    def get_merged_config(self, module_name: str) -> Dict[str, Any]:
        """
        获取合并后的配置（全局配置 + 模块配置）
        
        Args:
            module_name: 模块名称
            
        Returns:
            合并后的配置字典
        """
        global_config = self.get_global_config()
        module_config = self.get_module_config(module_name)
        
        # 合并配置（模块配置优先）
        merged = {**global_config, **module_config}
        return merged

