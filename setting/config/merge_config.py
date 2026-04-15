from typing import Any, Dict


def merge_config(default_configs: Dict[str, Any], configs: Dict[str, Any]) -> Dict[str, Any]:
    """深度合并配置字典
    
    Args:
        default_configs: 默认配置
        configs: 用户配置（优先级更高）
    
    Returns:
        合并后的配置字典
    """
    merged_dict: Dict[str, Any] = {}
    
    all_keys = set(default_configs.keys()) | set(configs.keys())
    
    for key in all_keys:
        default_value = default_configs.get(key)
        config_value = configs.get(key)
        
        if key not in configs:
            merged_dict[key] = default_value
        elif key not in default_configs:
            merged_dict[key] = config_value
        elif isinstance(default_value, dict) and isinstance(config_value, dict):
            merged_dict[key] = merge_config(default_value, config_value)
        else:
            merged_dict[key] = config_value
    
    return merged_dict
