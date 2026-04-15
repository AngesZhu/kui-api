import os
from pathlib import Path
from typing import Any, Dict

import yaml


from setting.logger_config import logger
from setting.config.merge_config import merge_config
from setting.config.setting_default import CONFIG
from setting.config.setting_entity import SettingModel


__all__ = ["settings"]

logger.info("""
 _                 _ _                                __ _       
| | ___   __ _  __| (_)_ __   __ _    ___ ___  _ __  / _(_) __ _ 
| |/ _ \ / _` |/ _` | | '_ \ / _` |  / __/ _ \| '_ \| |_| |/ _` |
| | (_) | (_| | (_| | | | | | (_| | | (_| (_) | | | |  _| | (_| |
|_|\___/ \__,_|\__,_|_|_| |_|\__, |  \___\___/|_| |_|_| |_|\__, |
                             |___/                         |___/ """)
logger.info("start the Kui Api application")

def load_config() -> SettingModel:
    """加载并验证配置文件
    
    Returns:
        SettingModel: 配置对象
    """
    try:
        # 获取项目根路径
        project_path = Path(__file__).resolve().parent.parent.parent
        config_file = project_path / "application.yaml"
        
        logger.info(f"loading environment configuration file from {config_file}")
        
        if not config_file.exists():
            logger.warning(f"Configuration file {config_file} not found, using default settings")
            yaml_config = {}
        else:
            with open(config_file, 'r', encoding='utf-8') as f:
                yaml_config = yaml.safe_load(f) or {}
        
        # 合并配置
        merged_config = merge_config(CONFIG, yaml_config)
        
        # 创建配置对象
        settings = SettingModel(**merged_config)
        
        logger.info("loading environment configuration file complete")
        return settings
        
    except Exception as e:
        logger.error(f"Failed to load configuration: {e}")
        raise

# 全局配置实例
settings = load_config()
