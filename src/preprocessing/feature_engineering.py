"""
Feature engineering for medical data
"""
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple

class MedicalFeatureEngineer:
    """
    Feature engineering for medical records
    """
    
    def __init__(self):
        """Initialize feature engineer"""
        pass
    
    def encode_categorical(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Encode categorical variables
        
        Args:
            df: DataFrame with medical data
            
        Returns:
            DataFrame with encoded categorical variables
        """
        df_encoded = df.copy()
        
        # Gender encoding
        df_encoded['gender_encoded'] = df_encoded['gender'].map({'Male': 0, 'Female': 1})
        
        # Blood type encoding (one-hot like)
        blood_type_map = {'A+': 0, 'A-': 1, 'B+': 2, 'B-': 3, 'AB+': 4, 'AB-': 5, 'O+': 6, 'O-': 7}
        df_encoded['blood_type_encoded'] = df_encoded['blood_type'].map(blood_type_map)
        
        # Smoking status encoding
        smoking_map = {'Non-smoker': 0, 'Former smoker': 1, 'Active smoker': 2, 'Passive smoker': 3}
        df_encoded['smoking_encoded'] = df_encoded['smoking_status'].map(smoking_map)
        
        # Alcohol status encoding
        alcohol_map = {'None': 0, 'Occasional': 1, 'Regular': 2, 'Heavy': 3}
        df_encoded['alcohol_encoded'] = df_encoded['alcohol_status'].map(alcohol_map)
        
        # Lifestyle activity encoding
        activity_map = {'Very low': 0, 'Low': 1, 'Normal': 2, 'High': 3}
        df_encoded['activity_encoded'] = df_encoded['lifestyle_activity'].map(activity_map)
        
        # Urine protein encoding
        urine_protein_map = {'Negative': 0, 'Trace': 1, 'Positive': 2, '2+': 3, '3+': 4}
        df_encoded['urine_protein_encoded'] = df_encoded['urine_protein'].map(urine_protein_map)
        
        # Urine glucose encoding
        urine_glucose_map = {'Negative': 0, 'Trace': 1, 'Positive': 2}
        df_encoded['urine_glucose_encoded'] = df_encoded['urine_glucose'].map(urine_glucose_map)
        
        # AFB result encoding
        afb_map = {'Negative': 0, 'Positive': 1, 'None': -1}
        df_encoded['afb_encoded'] = df_encoded['afb_result'].map(afb_map)
        
        return df_encoded
    
    def extract_numerical_features(self, df: pd.DataFrame) -> np.ndarray:
        """
        Extract numerical features from dataframe
        
        Args:
            df: DataFrame with medical data
            
        Returns:
            Numpy array of numerical features
        """
        numerical_features = [
            'age',
            'gender_encoded',
            'blood_type_encoded',
            'smoking_encoded',
            'alcohol_encoded',
            'activity_encoded',
            'systolic_bp',
            'diastolic_bp',
            'heart_rate',
            'respiratory_rate',
            'temperature',
            'spo2',
            'hemoglobin',
            'hematocrit',
            'leukosit',
            'trombosit',
            'glucose',
            'sgot',
            'sgpt',
            'ureum',
            'kreatinin',
            'urine_protein_encoded',
            'urine_glucose_encoded',
            'afb_encoded'
        ]
        
        # Filter to only existing columns
        existing_features = [f for f in numerical_features if f in df.columns]
        
        # Fill NaN with 0 for missing values
        features = df[existing_features].fillna(0).values
        
        return features
    
    def normalize_features(self, features: np.ndarray) -> np.ndarray:
        """
        Normalize features to [0, 1] range
        
        Args:
            features: Numpy array of features
            
        Returns:
            Normalized features
        """
        # Min-max normalization
        min_vals = features.min(axis=0, keepdims=True)
        max_vals = features.max(axis=0, keepdims=True)
        
        # Avoid division by zero
        range_vals = max_vals - min_vals
        range_vals[range_vals == 0] = 1
        
        normalized = (features - min_vals) / range_vals
        
        return normalized
    
    def prepare_features(self, df: pd.DataFrame) -> np.ndarray:
        """
        Prepare features from dataframe (encode + extract + normalize)
        
        Args:
            df: DataFrame with medical data
            
        Returns:
            Normalized numerical features array
        """
        df_encoded = self.encode_categorical(df)
        features = self.extract_numerical_features(df_encoded)
        features_normalized = self.normalize_features(features)
        
        return features_normalized

