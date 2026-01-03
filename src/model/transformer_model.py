"""
Transformer-based model for Medical CDSS
"""
import tensorflow as tf  # pyright: ignore[reportMissingImports]
from tensorflow import keras  # pyright: ignore[reportMissingImports]
from tensorflow.keras import layers  # pyright: ignore[reportMissingImports]
import numpy as np  # pyright: ignore[reportMissingImports]

from src.model.heads import MultiTaskHeads

class TransformerEncoder(layers.Layer):
    """
    Transformer Encoder Block
    """
    
    def __init__(self, embed_dim: int, num_heads: int, ff_dim: int, dropout_rate: float = 0.1):
        """
        Initialize transformer encoder
        
        Args:
            embed_dim: Embedding dimension
            num_heads: Number of attention heads
            ff_dim: Feed-forward dimension
            dropout_rate: Dropout rate
        """
        super().__init__()
        self.att = layers.MultiHeadAttention(num_heads=num_heads, key_dim=embed_dim)
        self.ffn = keras.Sequential([
            layers.Dense(ff_dim, activation="relu"),
            layers.Dense(embed_dim),
        ])
        self.layernorm1 = layers.LayerNormalization(epsilon=1e-6)
        self.layernorm2 = layers.LayerNormalization(epsilon=1e-6)
        self.dropout1 = layers.Dropout(dropout_rate)
        self.dropout2 = layers.Dropout(dropout_rate)
    
    def call(self, inputs, training=False):
        """
        Forward pass through encoder
        
        Args:
            inputs: Input tensor
            training: Whether in training mode
            
        Returns:
            Encoded output tensor
        """
        attn_output = self.att(inputs, inputs, training=training)
        attn_output = self.dropout1(attn_output, training=training)
        out1 = self.layernorm1(inputs + attn_output)
        ffn_output = self.ffn(out1)
        ffn_output = self.dropout2(ffn_output, training=training)
        return self.layernorm2(out1 + ffn_output)


class MedicalTransformerModel(keras.Model):
    """
    Complete Medical CDSS Transformer Model
    Combines text and tabular features
    """
    
    def __init__(self, config: dict):
        """
        Initialize medical transformer model
        
        Args:
            config: Model configuration dictionary
        """
        super().__init__()
        
        model_config = config['model']
        
        # Text processing branch
        vocab_size = model_config['vocab_size']
        max_seq_length = model_config['max_seq_length']
        embed_dim = model_config['embedding_dim']
        
        # Text embedding
        self.text_embedding = layers.Embedding(vocab_size, embed_dim, mask_zero=True)
        self.text_positional_embedding = layers.Embedding(max_seq_length, embed_dim)
        
        # Tabular features processing
        # Assuming ~24 numerical features
        self.tabular_dense = layers.Dense(embed_dim, activation='relu')
        
        # Transformer encoders
        num_layers = model_config['num_layers']
        num_heads = model_config['num_heads']
        ff_dim = model_config['feed_forward_dim']
        dropout_rate = model_config['dropout_rate']
        
        self.transformer_blocks = [
            TransformerEncoder(embed_dim, num_heads, ff_dim, dropout_rate)
            for _ in range(num_layers)
        ]
        
        # Feature fusion (text pooled + tabular embedded = 2*embed_dim -> embed_dim)
        self.feature_fusion = layers.Dense(embed_dim, activation='relu')
        
        # Global pooling for text sequences
        self.global_pool = layers.GlobalAveragePooling1D()
        
        # Multi-task heads
        self.task_heads = MultiTaskHeads(config)
        
        # Dropout
        self.dropout = layers.Dropout(dropout_rate)
        
        self.config = config
    
    def call(self, inputs, training=False):
        """
        Forward pass through model
        
        Args:
            inputs: Dictionary with 'text_sequences' and 'tabular_features'
            training: Whether in training mode
            
        Returns:
            Dictionary of predictions for all tasks
        """
        text_sequences = inputs['text_sequences']
        tabular_features = inputs['tabular_features']
        
        # Process text sequences
        seq_length = tf.shape(text_sequences)[1]
        positions = tf.range(start=0, limit=seq_length, delta=1)
        positions = self.text_positional_embedding(positions)
        
        text_embedded = self.text_embedding(text_sequences)
        text_embedded += positions
        
        # Apply transformer blocks to text
        text_features = text_embedded
        for transformer_block in self.transformer_blocks:
            text_features = transformer_block(text_features, training=training)
        
        # Global pooling on text
        text_pooled = self.global_pool(text_features)
        
        # Process tabular features
        tabular_embedded = self.tabular_dense(tabular_features)
        
        # Fuse text and tabular features
        # Expand tabular to match text sequence length if needed, or concatenate
        combined = tf.concat([text_pooled, tabular_embedded], axis=-1)
        fused = self.feature_fusion(combined)
        fused = self.dropout(fused, training=training)
        
        # Generate predictions through task heads
        predictions = self.task_heads(fused, training=training)
        
        return predictions
    
    def build_model(self, text_seq_shape: tuple, tabular_shape: tuple):
        """
        Build model with specific input shapes
        
        Args:
            text_seq_shape: Shape of text sequences (batch_size, seq_length)
            tabular_shape: Shape of tabular features (batch_size, num_features)
        """
        # Create dummy inputs
        text_input = tf.keras.Input(shape=text_seq_shape[1:], name='text_sequences')
        tabular_input = tf.keras.Input(shape=tabular_shape[1:], name='tabular_features')
        
        # Build model
        inputs = {
            'text_sequences': text_input,
            'tabular_features': tabular_input
        }
        outputs = self(inputs, training=False)
        
        return inputs, outputs

