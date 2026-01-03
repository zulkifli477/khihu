"""
Loss functions for multi-task medical AI model
"""
import tensorflow as tf
from tensorflow import keras

class MultiTaskLoss(keras.losses.Loss):
    """
    Multi-task loss function combining multiple objectives
    """
    
    def __init__(self, task_weights: dict = None):
        """
        Initialize multi-task loss
        
        Args:
            task_weights: Dictionary of weights for each task
        """
        super().__init__()
        self.task_weights = task_weights or {
            'diagnosis_primary': 1.0,
            'diagnosis_banding_1': 0.8,
            'diagnosis_banding_2': 0.6,
            'diagnosis_banding_3': 0.4,
            'severity': 0.7,
            'risk': 0.7
        }
        
    def call(self, y_true, y_pred):
        """
        Compute multi-task loss
        
        Args:
            y_true: True labels (dict)
            y_pred: Predicted labels (dict)
            
        Returns:
            Combined loss value
        """
        total_loss = 0.0
        
        for task_name in y_true.keys():
            if task_name in y_pred:
                # Sparse categorical crossentropy for classification tasks
                task_loss = keras.losses.sparse_categorical_crossentropy(
                    y_true[task_name],
                    y_pred[task_name],
                    from_logits=True
                )
                task_loss = tf.reduce_mean(task_loss)
                
                # Weight the task loss
                weight = self.task_weights.get(task_name, 1.0)
                total_loss += weight * task_loss
        
        return total_loss

