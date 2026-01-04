"""
X-ray Feature Extractor
Extracts feature vectors from X-ray images using CNN/ViT
Output: Feature vector, NOT diagnosis
"""
from typing import Dict, Any, Optional, Tuple
import numpy as np
import tensorflow as tf  # pyright: ignore[reportMissingImports]
from tensorflow import keras
from tensorflow.keras import layers

class XRayFeatureExtractor:
    """
    Extracts features from X-ray images
    Uses CNN-based architecture to extract feature vectors
    """
    
    def __init__(self, feature_dim: int = 256, input_size: Tuple[int, int] = (224, 224)):
        """
        Initialize X-ray feature extractor
        
        Args:
            feature_dim: Dimension of output feature vector
            input_size: Input image size (height, width)
        """
        self.feature_dim = feature_dim
        self.input_size = input_size
        self.model = None
        self._build_model()
    
    def _build_model(self):
        """Build CNN-based feature extraction model"""
        # Input
        inputs = keras.Input(shape=(*self.input_size, 1), name='xray_image')
        
        # CNN backbone (simple architecture, can be replaced with ResNet, etc.)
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
        
        self.model = keras.Model(inputs=inputs, outputs=features, name='xray_feature_extractor')
    
    def extract_features(self, image: np.ndarray, 
                        metadata: Optional[Dict[str, Any]] = None) -> np.ndarray:
        """
        Extract feature vector from X-ray image
        
        Args:
            image: X-ray image array (normalized, 224x224)
            metadata: Image metadata (optional)
            
        Returns:
            Feature vector (feature_dim,)
        """
        # Ensure correct shape
        if len(image.shape) == 2:
            image = np.expand_dims(image, axis=-1)
        
        # Add batch dimension
        if len(image.shape) == 3:
            image = np.expand_dims(image, axis=0)
        
        # Extract features
        features = self.model(image, training=False)
        
        return features.numpy()[0]  # Remove batch dimension
    
    def extract_features_batch(self, images: np.ndarray) -> np.ndarray:
        """
        Extract features from batch of images
        
        Args:
            images: Batch of images (batch, height, width, channels)
            
        Returns:
            Batch of feature vectors (batch, feature_dim)
        """
        features = self.model(images, training=False)
        return features.numpy()
    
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
    
    def get_model_summary(self) -> str:
        """Get model summary"""
        import io
        import sys
        old_stdout = sys.stdout
        sys.stdout = buffer = io.StringIO()
        self.model.summary()
        sys.stdout = old_stdout
        return buffer.getvalue()

