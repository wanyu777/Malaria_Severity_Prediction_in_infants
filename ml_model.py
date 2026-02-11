"""
Machine Learning Model Handler
Loads the malaria prediction model and scaler, performs predictions
"""

import joblib
import numpy as np
import os


class MalariaPredictor:
    
    def __init__(self, model_path, scaler_path):

        self.model = None
        self.scaler = None
        self.model_loaded = False
        
        # Load model and scaler
        try:
            if os.path.exists(model_path) and os.path.exists(scaler_path):
                self.model = joblib.load(model_path)
                self.scaler = joblib.load(scaler_path)
                self.model_loaded = True
                print(f"Model loaded successfully from {model_path}")
                print(f"Scaler loaded successfully from {scaler_path}")
            else:
                print(f"⚠ Warning: Model files not found. Creating dummy model for testing.")
                self._create_dummy_model()
        except Exception as e:
            print(f"Error loading model: {e}")
            print("Creating dummy model for testing.")
            self._create_dummy_model()
    
   
    def predict(self, fever, headache, chills, fatigue, weight, age, gender, location):
       
        if not self.model_loaded:
            return {
                'severity': 'Unknown',
                'confidence': 0.0,
                'error': 'Model not loaded'
            }
        
        try:
            # Preparing input data with all 8 features
            input_data = np.array([[fever, headache, chills, fatigue, gender, age, weight, location]])
            
            # Scaling the input using the loaded scaler
            input_scaled = self.scaler.transform(input_data)
            
            # Make prediction
            prediction = self.model.predict(input_scaled)[0]

            severity_map = {0: 'Mild', 1: 'Moderate', 2: 'Severe'}
            try:
                # Converting numpy types to int
                pred_key = int(prediction)
                severity_label = severity_map.get(pred_key, str(prediction))
            except Exception:
                severity_label = str(prediction)

           # prediction probability (confidence)
            probabilities = self.model.predict_proba(input_scaled)[0]
            confidence = float(max(probabilities) * 100)

            return {
                'severity': severity_label,
                'confidence': float(round(confidence, 2))
            }
        
        except Exception as e:
            print(f"Error during prediction: {e}")
            return {
                'severity': 'Error',
                'confidence': 0.0,
                'error': str(e)
            }
    
    def get_severity_info(self, severity):
        severity_info = {
            'Mild': {
                'color': '#28a745',
                'icon': '✓',
                'description': 'Low risk - Monitor symptoms and consult a doctor',
                'recommendation': 'Stay hydrated, rest, and monitor temperature.'
            },
            'Moderate': {
                'color': '#ffc107',
                'icon': '⚠',
                'description': 'Medium risk - Medical consultation recommended',
                'recommendation': 'Seek medical attention soon. The child may require antimalarial treatment.'
            },
            'Severe': {
                'color': '#dc3545',
                'icon': '⚠',
                'description': 'High risk - Immediate medical attention required',
                'recommendation': 'URGENT: Seek immediate medical care. This requires emergency treatment.'
            }
        }
        
        return severity_info.get(severity, {
            'color': '#6c757d',
            'icon': '?',
            'description': 'Unknown severity level',
            'recommendation': 'Please consult a healthcare provider.'
        })
