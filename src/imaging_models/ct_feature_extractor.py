"""
CT Feature Extractor
Extracts feature vectors from CT images
Output: Feature vector, NOT diagnosis
"""
from typing import Dict, Any, Optional, Tuple, List
import numpy as np
import tensorflow as tf  # pyright: ignore[reportMissingImports]
from tensorflow import keras
from tensorflow.keras import layers

class CTFeatureExtractor:
    """
    Extracts features from CT images
    Handles 3D CT volumes or 2D CT slices
    """
    
    def __init__(self, feature_dim: int = 256, input_size: Tuple[int, int] = (224, 224)):
        """
        Initialize CT feature extractor
        
        Args:
            feature_dim: Dimension of output feature vector
            input_size: Input image size (height, width)
        """
        self.feature_dim = feature_dim
        self.input_size = input_size
        self.model = None
        self._build_model()
    
    def _build_model(self):
        """Build CNN-based feature extraction model for CT"""
        # Input (single slice)
        inputs = keras.Input(shape=(*self.input_size, 1), name='ct_slice')
        
        # CNN backbone
        x = layers.Conv2D(32, 3, activation='relu', padding='same')(inputs)
        x = layers.MaxPooling2D(2)(x)
        x = layers.Conv2D(64, 3, activation='relu', padding='same')(x)
        x = layers.MaxPooling2D(2)(x)
        x = layers.Conv2D(128, 3, activation='relu', padding='same')(x)
        x = layers.MaxPooling2D(2)(x)
        x = layers.Conv2D(256, 3, activation='relu', padding='same')(x)
        x = layers.GlobalAveragePooling2D()(x)
        
        # Feature vector
        features = layers.Dense(self.feature_dim, activation='relu', name='features')(x)
        
        self.model = keras.Model(inputs=inputs, outputs=features, name='ct_feature_extractor')
    
    def extract_features_from_slice(self, ct_slice: np.ndarray,
                                   window_preset: Optional[str] = None,
                                   metadata: Optional[Dict[str, Any]] = None) -> np.ndarray:
        """
        Extract features from single CT slice
        
        Args:
            ct_slice: CT slice image array
            window_preset: Window preset (optional)
            metadata: Image metadata (optional)
            
        Returns:
            Feature vector
        """
        # Ensure correct shape
        if len(ct_slice.shape) == 2:
            ct_slice = np.expand_dims(ct_slice, axis=-1)
        
        # Add batch dimension
        if len(ct_slice.shape) == 3:
            ct_slice = np.expand_dims(ct_slice, axis=0)
        
        # Extract features
        features = self.model(ct_slice, training=False)
        
        return features.numpy()[0]
    
    def extract_features_from_volume(self, ct_volume: np.ndarray,
                                    window_preset: Optional[str] = None,
                                    slice_indices: Optional[List[int]] = None) -> np.ndarray:
        """
        Extract features from CT volume (multiple slices)
        
        Args:
            ct_volume: CT volume array (slices, height, width)
            window_preset: Window preset (optional)
            slice_indices: Indices of slices to use (optional, uses all if None)
            
        Returns:
            Aggregated feature vector
        """
        if slice_indices is None:
            slice_indices = list(range(len(ct_volume)))
        
        # Extract features from selected slices
        slice_features = []
        for idx in slice_indices:
            if 0 <= idx < len(ct_volume):
                slice_feat = self.extract_features_from_slice(
                    ct_volume[idx],
                    window_preset=window_preset
                )
                slice_features.append(slice_feat)
        
        # Aggregate features (mean pooling)
        if slice_features:
            aggregated = np.mean(slice_features, axis=0)
        else:
            aggregated = np.zeros(self.feature_dim)
        
        return aggregated
    
    def load_weights(self, weights_path: str):
        """
        Load pre-trained weights
        
        Args:
            weights_path: Path to weights file
        """
        try:
            self.model.load_weights(weights_path)
        except Exception as e:
            print(f"Warning: Could not load weights from {weights_path}: {e}")
            print("Using randomly initialized weights")

