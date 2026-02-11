"""
Routes for the Malaria Prediction System
Handles all HTTP requests and responses
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Infant, Prediction
from werkzeug.security import check_password_hash

# Create Blueprint
main = Blueprint('main', __name__)


# ============================================================================
# AUTHENTICATION ROUTES
# ============================================================================

@main.route('/')
def index():
    """Home page - redirect to dashboard if logged in, otherwise to login"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('main.login'))


@main.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not name or not email or not password:
            flash('All fields are required', 'danger')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'danger')
            return render_template('register.html')
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please login.', 'warning')
            return redirect(url_for('main.login'))
        
        # Create new user
        new_user = User(name=name, email=email)
        new_user.set_password(password)
        
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('main.login'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred. Please try again.', 'danger')
            print(f"Error during registration: {e}")
    
    return render_template('register.html')


@main.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False) == 'on'
        
        if not email or not password:
            flash('Email and password are required', 'danger')
            return render_template('login.html')
        
        # Find user by email
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f'Welcome back, {user.name}!', 'success')
            
            # Redirect to next page or dashboard
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.dashboard'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('login.html')


@main.route('/logout')
@login_required
def logout():
    """Logout the current user"""
    logout_user()
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('main.login'))


# ============================================================================
# DASHBOARD AND CHILD MANAGEMENT ROUTES
# ============================================================================

@main.route('/dashboard')
@login_required
def dashboard():
    """User dashboard - shows all registered children"""
    # Get all infants belonging to the current user
    children = Infant.query.filter_by(user_id=current_user.id).order_by(Infant.created_at.desc()).all()
    
    # Get recent predictions count
    total_predictions = 0
    for child in children:
        total_predictions += len(child.predictions)
    
    return render_template('dashboard.html', 
                         children=children, 
                         total_predictions=total_predictions)


@main.route('/add-child', methods=['GET', 'POST'])
@login_required
def add_child():
    """Add a new child/infant to the system"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        age = request.form.get('age', '').strip()
        gender = request.form.get('gender', '').strip()
        
        # Validation
        if not name or not age or not gender:
            flash('All fields are required', 'danger')
            return render_template('add_child.html')
        
        try:
            age = int(age)
            if age < 0 or age > 216:  # 0-18 years (216 months)
                flash('Age must be between 0 and 216 months (18 years)', 'danger')
                return render_template('add_child.html')
        except ValueError:
            flash('Invalid age format', 'danger')
            return render_template('add_child.html')
        
        if gender not in ['Male', 'Female']:
            flash('Invalid gender selection', 'danger')
            return render_template('add_child.html')
        
        # Create new infant
        new_infant = Infant(
            name=name,
            age=age,
            gender=gender,
            user_id=current_user.id
        )
        
        try:
            db.session.add(new_infant)
            db.session.commit()
            flash(f'Child "{name}" added successfully!', 'success')
            return redirect(url_for('main.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while adding the child', 'danger')
            print(f"Error adding child: {e}")
    
    return render_template('add_child.html')


@main.route('/delete-child/<int:child_id>', methods=['POST'])
@login_required
def delete_child(child_id):
    """Delete a child and all associated predictions"""
    child = Infant.query.get_or_404(child_id)
    
    # Security check: ensure the child belongs to the current user
    if child.user_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('main.dashboard'))
    
    try:
        child_name = child.name
        db.session.delete(child)
        db.session.commit()
        flash(f'Child "{child_name}" and all related predictions deleted', 'info')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting', 'danger')
        print(f"Error deleting child: {e}")
    
    return redirect(url_for('main.dashboard'))


# ============================================================================
# PREDICTION ROUTES
# ============================================================================

@main.route('/predict/<int:child_id>')
@login_required
def predict_page(child_id):
    """Prediction form page for a specific child"""
    child = Infant.query.get_or_404(child_id)
    
    # Security check: ensure the child belongs to the current user
    if child.user_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('main.dashboard'))
    
    return render_template('predict.html', child=child)


@main.route('/api/predict', methods=['POST'])
@login_required
def api_predict():
    """
    API endpoint for malaria prediction
    Receives symptoms, performs prediction, saves to database
    """
    try:
        data = request.get_json()
        
        # Extract and validate input data
        child_id = data.get('child_id')
        weight = float(data.get('weight', 0))

        # Fetch child early so defaults can use stored values
        child = Infant.query.get(child_id)

        # Symptoms: accept 1/0 (or booleans). Keep ints for model, bools for DB storage
        fever_int = int(data.get('fever', 0))
        headache_int = int(data.get('headache', 0))
        chills_int = int(data.get('chills', 0))
        fatigue_int = int(data.get('fatigue', 0))

        # Convert to booleans for DB
        fever = bool(fever_int)
        headache = bool(headache_int)
        chills = bool(chills_int)
        fatigue = bool(fatigue_int)

        # Location: accept numeric 0 (Rural) / 1 (Urban) or fallback strings
        loc_raw = data.get('location', 0)
        try:
            location_int = int(loc_raw)
        except Exception:
            location_int = 1 if str(loc_raw).lower() == 'urban' else 0

        # Gender: accept numeric 1 (Male) / 0 (Female) or string
        gender_raw = data.get('gender', child.gender if child else None)
        try:
            gender_int = int(gender_raw)
        except Exception:
            gender_int = 1 if str(gender_raw).lower() == 'male' else 0
        
        # Map numeric gender to string for storage
        gender_str = 'Male' if gender_int == 1 else 'Female'

        age = int(data.get('age', 0))
        
        # Validate child exists and belongs to user
        if not child or child.user_id != current_user.id:
            return jsonify({'success': False, 'error': 'Invalid child ID'}), 403
        
        # Validate input ranges
        if not (2.0 <= weight <= 100.0):
            return jsonify({'success': False, 'error': 'Weight must be between 2 kg and 100 kg'}), 400
        
        if age < 0 or age > 216:
            return jsonify({'success': False, 'error': 'Age must be between 0 and 216 months'}), 400
        
        if location_int not in (0, 1):
            return jsonify({'success': False, 'error': 'Location must be 0 (Rural) or 1 (Urban)'}), 400
        
        # Get the ML model from app context
        from flask import current_app
        predictor = current_app.predictor
        
        # Map numeric location to string for storage, but pass numeric to model
        location_str = 'Urban' if location_int == 1 else 'Rural'

        # Make prediction with all parameters (model expects numeric flags and numeric gender)
        # Order: fever, headache, chills, fatigue, weight, age, gender, location
        result = predictor.predict(fever_int, headache_int, chills_int, fatigue_int, weight, age, gender_int, location_int)
        
        if 'error' in result:
            return jsonify({'success': False, 'error': result['error']}), 500
        
        # Save prediction to database (store numeric binary flags for symptoms, gender, location)
        new_prediction = Prediction(
            weight=weight,
            fever=fever_int,
            headache=headache_int,
            chills=chills_int,
            fatigue=fatigue_int,
            location=location_int,
            gender=gender_int,
            age=age,
            severity_result=result['severity'],
            confidence=result['confidence'],
            infant_id=child_id
        )
        
        db.session.add(new_prediction)
        db.session.commit()
        
        # Get severity info for response
        severity_info = predictor.get_severity_info(result['severity'])
        
        # Return prediction result
        return jsonify({
            'success': True,
            'severity': result['severity'],
            'confidence': result['confidence'],
            'severity_info': severity_info,
            'child_name': child.name,
            'prediction_id': new_prediction.id
        })
    
    except ValueError as e:
        return jsonify({'success': False, 'error': 'Invalid input format'}), 400
    except Exception as e:
        import traceback
        db.session.rollback()
        # Print full traceback to server console for debugging
        traceback.print_exc()
        # If the app is running in debug mode, include the exception text in the response
        from flask import current_app
        if getattr(current_app, 'debug', False):
            return jsonify({'success': False, 'error': 'An error occurred during prediction', 'exception': str(e)}), 500
        return jsonify({'success': False, 'error': 'An error occurred during prediction'}), 500


# ============================================================================
# HISTORY ROUTE
# ============================================================================

@main.route('/history')
@login_required
def history():
    """View all prediction history for all children of the current user"""
    # Get all children of the current user
    children = Infant.query.filter_by(user_id=current_user.id).all()
    child_ids = [child.id for child in children]
    
    # Get all predictions for these children
    predictions = Prediction.query.filter(
        Prediction.infant_id.in_(child_ids)
    ).order_by(Prediction.timestamp.desc()).all()
    
    return render_template('history.html', predictions=predictions)


@main.route('/history/<int:child_id>')
@login_required
def child_history(child_id):
    """View prediction history for a specific child"""
    child = Infant.query.get_or_404(child_id)
    
    # Security check
    if child.user_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('main.dashboard'))
    
    predictions = Prediction.query.filter_by(
        infant_id=child_id
    ).order_by(Prediction.timestamp.desc()).all()
    
    return render_template('child_history.html', child=child, predictions=predictions)
