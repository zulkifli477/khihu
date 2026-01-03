"""
Helper utility functions
"""
import yaml
import os
from typing import Dict, Any, List
import numpy as np

def load_yaml_config(config_path: str) -> Dict[str, Any]:
    """
    Load YAML configuration file
    
    Args:
        config_path: Path to YAML config file
        
    Returns:
        Dictionary containing config data
    """
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    return config

def ensure_dir(directory: str) -> None:
    """
    Ensure directory exists, create if not
    
    Args:
        directory: Directory path
    """
    os.makedirs(directory, exist_ok=True)

def normalize_vital_signs(vital_signs: Dict[str, float]) -> Dict[str, float]:
    """
    Normalize vital signs to standard ranges
    
    Args:
        vital_signs: Dictionary of vital signs
        
    Returns:
        Normalized vital signs
    """
    normalized = {}
    
    # Normalization ranges (min, max)
    ranges = {
        'systolic_bp': (80, 200),
        'diastolic_bp': (50, 120),
        'heart_rate': (40, 150),
        'respiratory_rate': (10, 30),
        'temperature': (35.0, 40.0),
        'spo2': (85, 100)
    }
    
    for key, value in vital_signs.items():
        if key in ranges and value is not None:
            min_val, max_val = ranges[key]
            normalized[key] = (value - min_val) / (max_val - min_val)
            normalized[key] = max(0.0, min(1.0, normalized[key]))  # Clip to [0, 1]
        else:
            normalized[key] = value
    
    return normalized

def normalize_lab_values(lab_values: Dict[str, float]) -> Dict[str, float]:
    """
    Normalize laboratory values
    
    Args:
        lab_values: Dictionary of lab values
        
    Returns:
        Normalized lab values
    """
    normalized = {}
    
    # Common normal ranges for normalization
    ranges = {
        'hemoglobin': (7, 18),
        'hematocrit': (25, 55),
        'leukosit': (2000, 20000),
        'trombosit': (100000, 500000),
        'glucose': (70, 300),
        'sgot': (10, 100),
        'sgpt': (10, 100),
        'ureum': (10, 50),
        'kreatinin': (0.5, 2.5)
    }
    
    for key, value in lab_values.items():
        if key in ranges and value is not None:
            min_val, max_val = ranges[key]
            normalized[key] = (value - min_val) / (max_val - min_val)
            normalized[key] = max(0.0, min(1.0, normalized[key]))
        else:
            normalized[key] = value
    
    return normalized

