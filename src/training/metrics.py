"""
Metrics for medical AI model evaluation
"""
import tensorflow as tf
from tensorflow import keras
import numpy as np

class MedicalMetrics:
    """
    Metrics for multi-task medical AI model
    """
    
    def __init__(self, num_classes_dict: dict):
        """
        Initialize metrics
        
        Args:
            num_classes_dict: Dictionary mapping task names to number of classes
        """
        self.num_classes_dict = num_classes_dict
        self.metrics_dict = {}
        
        # Initialize metrics for each task
        for task_name, num_classes in num_classes_dict.items():
            self.metrics_dict[task_name] = {
                'accuracy': keras.metrics.SparseCategoricalAccuracy(name=f'{task_name}_acc'),
                'top3_accuracy': keras.metrics.SparseTopKCategoricalAccuracy(k=3, name=f'{task_name}_top3_acc')
            }
    
    def update_state(self, y_true: dict, y_pred: dict):
        """
        Update metrics state
        
        Args:
            y_true: True labels dictionary
            y_pred: Predicted labels dictionary
        """
        for task_name in y_true.keys():
            if task_name in y_pred and task_name in self.metrics_dict:
                self.metrics_dict[task_name]['accuracy'].update_state(
                    y_true[task_name],
                    y_pred[task_name]
                )
                self.metrics_dict[task_name]['top3_accuracy'].update_state(
                    y_true[task_name],
                    y_pred[task_name]
                )
    
    def result(self) -> dict:
        """
        Get current metric values
        
        Returns:
            Dictionary of metric values
        """
        results = {}
        for task_name, metrics in self.metrics_dict.items():
            results[task_name] = {
                metric_name: metric.result().numpy()
                for metric_name, metric in metrics.items()
            }
        return results
    
    def reset_states(self):
        """
        Reset all metric states
        """
        for metrics in self.metrics_dict.values():
            for metric in metrics.values():
                metric.reset_states()

