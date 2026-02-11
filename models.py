"""
Database models for Malaria Prediction System
Defines User, Infant, and Prediction models with relationships
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# Initialize SQLAlchemy
db = SQLAlchemy()


class User(UserMixin, db.Model):
    """
    User model for authentication
    Relationship: One User -> Many Infants
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship: One user can have many infants (children)
    infants = db.relationship('Infant', backref='parent', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set the user password"""
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify the password against the hash"""
        return check_password_hash(self.password, password)
    
    def __repr__(self):
        return f'<User {self.email}>'


class Infant(db.Model):
    """
    Infant (Child) model
    Relationship: One Infant belongs to One User
    Relationship: One Infant -> Many Predictions
    """
    __tablename__ = 'infants'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)  # Age in months
    gender = db.Column(db.String(10), nullable=False)  # 'Male' or 'Female'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign Key: Links to User
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relationship: One infant can have many predictions
    predictions = db.relationship('Prediction', backref='child', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Infant {self.name}>'


class Prediction(db.Model):
    """
    Prediction model - stores malaria prediction results
    Relationship: One Prediction belongs to One Infant
    """
    __tablename__ = 'predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Symptoms (binary: 1=Yes, 0=No)
    fever = db.Column(db.Integer, nullable=False)  # 1=Yes, 0=No
    headache = db.Column(db.Integer, nullable=False)  # 1=Yes, 0=No
    chills = db.Column(db.Integer, nullable=False)  # 1=Yes, 0=No
    fatigue = db.Column(db.Integer, nullable=False)  # 1=Yes, 0=No
    
    # Additional features
    weight = db.Column(db.Float, nullable=False)  # Weight in kg
    age = db.Column(db.Integer, nullable=False)  # Age in months (from infant)
    gender = db.Column(db.Integer, nullable=False)  # 1=Male, 0=Female
    location = db.Column(db.Integer, nullable=False)  # 1=Urban, 0=Rural
    
    # Prediction results
    severity_result = db.Column(db.String(50), nullable=False)  # e.g., 'Mild', 'Moderate', 'Severe'
    confidence = db.Column(db.Float, nullable=False)  # Confidence score (0-100)
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign Key: Links to Infant
    infant_id = db.Column(db.Integer, db.ForeignKey('infants.id'), nullable=False)
    
    def __repr__(self):
        return f'<Prediction {self.severity_result} at {self.timestamp}>'
