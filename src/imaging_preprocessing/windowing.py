"""
CT Windowing
Applies windowing (window/level) for CT images
"""
from typing import Dict, Any, Optional, Tuple
import numpy as np

class CTWindowing:
    """
    CT windowing for optimal visualization
    Applies window center and width for different tissue types
    """
    
    def __init__(self):
        """Initialize CT windowing"""
        # Standard CT window presets
        self.window_presets = {
            'lung': {'center': -600, 'width': 1500},
            'mediastinum': {'center': 40, 'width': 400},
            'bone': {'center': 400, 'width': 1800},
            'brain': {'center': 40, 'width': 80},
            'abdomen': {'center': 40, 'width': 400},
            'soft_tissue': {'center': 40, 'width': 400}
        }
    
    def apply_window(self, ct_image: np.ndarray,
                    window_center: Optional[float] = None,
                    window_width: Optional[float] = None,
                    preset: Optional[str] = None) -> np.ndarray:
        """
        Apply windowing to CT image
        
        Args:
            ct_image: CT image array (in Hounsfield units)
            window_center: Window center (optional)
            window_width: Window width (optional)
            preset: Window preset name (optional)
            
        Returns:
            Windowed image array
        """
        # Use preset if provided
        if preset and preset in self.window_presets:
            window_center = self.window_presets[preset]['center']
            window_width = self.window_presets[preset]['width']
        
        # Default window if not specified
        if window_center is None:
            window_center = 40
        if window_width is None:
            window_width = 400
        
        # Calculate window bounds
        window_min = window_center - window_width / 2
        window_max = window_center + window_width / 2
        
        # Apply windowing
        windowed = np.clip(ct_image, window_min, window_max)
        windowed = (windowed - window_min) / (window_max - window_min)
        
        return windowed
    
    def apply_multi_window(self, ct_image: np.ndarray,
                          body_part: Optional[str] = None) -> Dict[str, np.ndarray]:
        """
        Apply multiple window presets for different views
        
        Args:
            ct_image: CT image array
            body_part: Body part (for preset selection)
            
        Returns:
            Dictionary of windowed images
        """
        windows = {}
        
        # Determine relevant presets based on body part
        if body_part:
            body_part_lower = body_part.lower()
            if 'chest' in body_part_lower or 'thorax' in body_part_lower:
                presets = ['lung', 'mediastinum']
            elif 'head' in body_part_lower or 'brain' in body_part_lower:
                presets = ['brain', 'bone']
            elif 'abdomen' in body_part_lower:
                presets = ['abdomen', 'soft_tissue']
            else:
                presets = ['soft_tissue', 'bone']
        else:
            presets = ['soft_tissue', 'lung', 'bone']
        
        for preset in presets:
            windows[preset] = self.apply_window(ct_image, preset=preset)
        
        return windows
    
    def get_recommended_window(self, body_part: Optional[str] = None,
                               study_description: Optional[str] = None) -> Tuple[float, float]:
        """
        Get recommended window center and width
        
        Args:
            body_part: Body part examined
            study_description: Study description
            
        Returns:
            Tuple of (window_center, window_width)
        """
        if body_part:
            body_part_lower = body_part.lower()
            if 'chest' in body_part_lower or 'thorax' in body_part_lower:
                preset = self.window_presets['lung']
                return preset['center'], preset['width']
            elif 'head' in body_part_lower or 'brain' in body_part_lower:
                preset = self.window_presets['brain']
                return preset['center'], preset['width']
            elif 'abdomen' in body_part_lower:
                preset = self.window_presets['abdomen']
                return preset['center'], preset['width']
        
        # Default
        preset = self.window_presets['soft_tissue']
        return preset['center'], preset['width']

