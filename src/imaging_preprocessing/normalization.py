"""
Imaging Normalization
Normalizes medical images for feature extraction
"""
from typing import Dict, Any, Optional, Tuple, List
import numpy as np
import tensorflow as tf  # pyright: ignore[reportMissingImports]

class ImagingNormalizer:
    """
    Normalizes medical images (orientation, resolution, intensity)
    """
    
    def __init__(self, target_size: Tuple[int, int] = (224, 224)):
        """
        Initialize imaging normalizer
        
        Args:
            target_size: Target image size (height, width)
        """
        self.target_size = target_size
    
    def normalize(self, image: np.ndarray, 
                 metadata: Optional[Dict[str, Any]] = None) -> np.ndarray:
        """
        Normalize image for feature extraction
        
        Args:
            image: Input image array
            metadata: Image metadata (optional)
            
        Returns:
            Normalized image array
        """
        # Convert to float32
        if image.dtype != np.float32:
            image = image.astype(np.float32)
        
        # Handle orientation (if metadata available)
        if metadata:
            image = self._apply_orientation(image, metadata)
        
        # Resize to target size
        image = self._resize_image(image)
        
        # Normalize intensity to [0, 1]
        image = self._normalize_intensity(image)
        
        return image
    
    def _apply_orientation(self, image: np.ndarray, 
                          metadata: Dict[str, Any]) -> np.ndarray:
        """
        Apply orientation correction based on metadata
        
        Args:
            image: Input image
            metadata: Image metadata
            
        Returns:
            Oriented image
        """
        # In real implementation, would use ImageOrientationPatient
        # For now, return as-is
        return image
    
    def _resize_image(self, image: np.ndarray) -> np.ndarray:
        """
        Resize image to target size
        
        Args:
            image: Input image
            
        Returns:
            Resized image
        """
        if len(image.shape) == 2:
            # 2D image (X-ray)
            import tensorflow as tf
            image_tensor = tf.expand_dims(image, axis=-1)
            image_tensor = tf.image.resize(image_tensor, self.target_size)
            return np.squeeze(image_tensor.numpy(), axis=-1)
        elif len(image.shape) == 3:
            # 3D image (CT slice)
            import tensorflow as tf
            image_tensor = tf.image.resize(image, self.target_size)
            return image_tensor.numpy()
        else:
            return image
    
    def _normalize_intensity(self, image: np.ndarray) -> np.ndarray:
        """
        Normalize intensity to [0, 1] range
        
        Args:
            image: Input image
            
        Returns:
            Normalized image
        """
        min_val = np.min(image)
        max_val = np.max(image)
        
        if max_val > min_val:
            normalized = (image - min_val) / (max_val - min_val)
        else:
            normalized = image
        
        return np.clip(normalized, 0.0, 1.0)
    
    def normalize_batch(self, images: List[np.ndarray],
                       metadata_list: Optional[List[Dict[str, Any]]] = None) -> np.ndarray:
        """
        Normalize batch of images
        
        Args:
            images: List of image arrays
            metadata_list: List of metadata (optional)
            
        Returns:
            Batch of normalized images
        """
        normalized = []
        for i, image in enumerate(images):
            metadata = metadata_list[i] if metadata_list and i < len(metadata_list) else None
            norm_image = self.normalize(image, metadata)
            normalized.append(norm_image)
        
        return np.asarray(normalized)

