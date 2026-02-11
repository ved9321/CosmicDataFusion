"""
ML Anomaly Detection Module for Astronomical Data
Uses Isolation Forest for detecting anomalous observations
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Tuple, Optional
import pickle
import os


class AnomalyDetector:
    """
    Detects anomalies in astronomical observations using Isolation Forest
    """
    
    def __init__(self, contamination: float = 0.1, random_state: int = 42):
        """
        Initialize the anomaly detector
        
        Parameters:
        -----------
        contamination : float
            Expected proportion of outliers (0.0 to 0.5)
        random_state : int
            Random seed for reproducibility
        """
        self.contamination = contamination
        self.random_state = random_state
        self.model = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_estimators=100
        )
        self.scaler = StandardScaler()
        self.feature_columns = None
        self.is_fitted = False
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare feature matrix from DataFrame
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input data
        
        Returns:
        --------
        pd.DataFrame : Feature matrix
        """
        # If we have trained feature columns, ensure consistency
        if self.is_fitted and self.feature_columns is not None:
            # Use the same features as training
            available_features = [col for col in self.feature_columns if col in df.columns]
            missing_features = [col for col in self.feature_columns if col not in df.columns]
            
            # Create dataframe with all expected features
            X = pd.DataFrame(index=df.index)
            
            # Add available features
            for col in available_features:
                X[col] = df[col]
            
            # Add missing features with zeros
            for col in missing_features:
                X[col] = 0.0
            
            # Ensure column order matches training
            X = X[self.feature_columns]
            
            # Handle missing values
            X = X.fillna(0.0)
            
            return X
        
        # First time training - select available features
        feature_cols = []
        
        # Positional features
        if 'ra_degrees' in df.columns:
            feature_cols.append('ra_degrees')
        if 'dec_degrees' in df.columns:
            feature_cols.append('dec_degrees')
        
        # Photometric features
        if 'magnitude' in df.columns:
            feature_cols.append('magnitude')
        if 'magnitude_error' in df.columns:
            feature_cols.append('magnitude_error')
        if 'flux_watts' in df.columns:
            feature_cols.append('flux_watts')
        
        # Distance features
        if 'distance_meters' in df.columns:
            feature_cols.append('distance_meters')
        if 'parallax_arcsec' in df.columns:
            feature_cols.append('parallax_arcsec')
        
        # Proper motion features
        if 'pm_ra' in df.columns:
            feature_cols.append('pm_ra')
        if 'pm_dec' in df.columns:
            feature_cols.append('pm_dec')
        
        # Radial velocity
        if 'radial_velocity_ms' in df.columns:
            feature_cols.append('radial_velocity_ms')
        
        # Extract features
        X = df[feature_cols].copy()
        
        # Handle missing values
        X = X.fillna(0.0)
        
        self.feature_columns = feature_cols
        return X
    
    def fit(self, df: pd.DataFrame) -> 'AnomalyDetector':
        """
        Fit the anomaly detection model
        
        Parameters:
        -----------
        df : pd.DataFrame
            Training data
        
        Returns:
        --------
        self : AnomalyDetector
        """
        X = self.prepare_features(df)
        
        # Fit scaler
        X_scaled = self.scaler.fit_transform(X)
        
        # Fit model
        self.model.fit(X_scaled)
        self.is_fitted = True
        
        print(f"Anomaly detector fitted on {len(X)} samples with {len(self.feature_columns)} features")
        return self
    
    def predict(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Predict anomalies in new data
        
        Parameters:
        -----------
        df : pd.DataFrame
            Data to check for anomalies
        
        Returns:
        --------
        tuple : (predictions, anomaly_scores)
            predictions: 1 for normal, -1 for anomaly
            anomaly_scores: anomaly score for each sample (lower = more anomalous)
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction. Call fit() first.")
        
        X = self.prepare_features(df)
        X_scaled = self.scaler.transform(X)
        
        # Predict (-1 for anomalies, 1 for normal)
        predictions = self.model.predict(X_scaled)
        
        # Get anomaly scores (lower scores = more anomalous)
        anomaly_scores = self.model.score_samples(X_scaled)
        
        return predictions, anomaly_scores
    
    def detect_anomalies(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Detect anomalies and add results to DataFrame
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input data
        
        Returns:
        --------
        pd.DataFrame : DataFrame with anomaly predictions and scores
        """
        if not self.is_fitted:
            # Fit on the provided data if not already fitted
            self.fit(df)
        
        predictions, scores = self.predict(df)
        
        df = df.copy()
        df['is_anomaly'] = (predictions == -1).astype(int)
        df['anomaly_score'] = scores
        
        return df
    
    def get_anomalies(self, df: pd.DataFrame, threshold: Optional[float] = None) -> pd.DataFrame:
        """
        Get only the anomalous data points
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input data with anomaly predictions
        threshold : float, optional
            Custom anomaly score threshold (if None, use model's decision)
        
        Returns:
        --------
        pd.DataFrame : Anomalous data points
        """
        if 'is_anomaly' not in df.columns:
            df = self.detect_anomalies(df)
        
        if threshold is not None:
            return df[df['anomaly_score'] < threshold]
        else:
            return df[df['is_anomaly'] == 1]
    
    def save_model(self, filepath: str):
        """
        Save the trained model to disk
        
        Parameters:
        -----------
        filepath : str
            Path to save the model
        """
        if not self.is_fitted:
            raise ValueError("Cannot save unfitted model")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'contamination': self.contamination
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """
        Load a trained model from disk
        
        Parameters:
        -----------
        filepath : str
            Path to the saved model
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_columns = model_data['feature_columns']
        self.contamination = model_data['contamination']
        self.is_fitted = True
        
        print(f"Model loaded from {filepath}")
    
    def get_feature_importance(self) -> Dict[str, float]:
        """
        Get feature importance based on anomaly detection
        
        Returns:
        --------
        Dict : Feature importance scores
        """
        if not self.is_fitted or self.feature_columns is None:
            return {}
        
        # For Isolation Forest, we can approximate importance by checking
        # which features contribute most to splits
        # This is a simplified version
        return {col: 1.0 / len(self.feature_columns) for col in self.feature_columns}


def analyze_anomalies(df_with_anomalies: pd.DataFrame) -> Dict:
    """
    Analyze detected anomalies and generate summary statistics
    
    Parameters:
    -----------
    df_with_anomalies : pd.DataFrame
        DataFrame with anomaly predictions
    
    Returns:
    --------
    Dict : Summary statistics
    """
    total = len(df_with_anomalies)
    anomalies = df_with_anomalies[df_with_anomalies['is_anomaly'] == 1]
    n_anomalies = len(anomalies)
    
    summary = {
        'total_points': total,
        'n_anomalies': n_anomalies,
        'anomaly_rate': n_anomalies / total if total > 0 else 0,
        'mean_anomaly_score': df_with_anomalies['anomaly_score'].mean(),
        'min_anomaly_score': df_with_anomalies['anomaly_score'].min(),
        'max_anomaly_score': df_with_anomalies['anomaly_score'].max(),
    }
    
    if n_anomalies > 0:
        summary['anomaly_characteristics'] = {
            'mean_ra': anomalies['ra_degrees'].mean() if 'ra_degrees' in anomalies.columns else None,
            'mean_dec': anomalies['dec_degrees'].mean() if 'dec_degrees' in anomalies.columns else None,
            'mean_magnitude': anomalies['magnitude'].mean() if 'magnitude' in anomalies.columns else None,
        }
    
    return summary