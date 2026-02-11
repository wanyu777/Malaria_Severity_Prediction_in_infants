"""
Configuration settings for the Malaria Prediction System
"""

import os

class Config:
    """Application configuration"""
    
    # Flask secret key for sessions (change this in production!)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'malaria-prediction-secret-key-2024'
    
    # Database configuration - SQLite local database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///malaria_prediction.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Model file paths
    MODEL_PATH = 'malaria_model_RF.pkl'
    SCALER_PATH = 'scaler.pkl'
