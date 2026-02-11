/**
 * Malaria Prediction System - Client-Side JavaScript
 * Handles interactive features and form validations
 */

// Auto-hide flash messages after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    const alerts = document.querySelectorAll('.alert');
    
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transition = 'opacity 0.5s ease';
            
            setTimeout(() => {
                alert.remove();
            }, 500);
        }, 5000);
    });
});

// Form validation for registration
if (document.getElementById('confirm_password')) {
    const password = document.getElementById('password');
    const confirmPassword = document.getElementById('confirm_password');
    
    confirmPassword.addEventListener('input', function() {
        if (password.value !== confirmPassword.value) {
            confirmPassword.setCustomValidity('Passwords do not match');
        } else {
            confirmPassword.setCustomValidity('');
        }
    });
}

// Smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Confirm before deleting child
document.querySelectorAll('form[action*="delete-child"]').forEach(form => {
    form.addEventListener('submit', function(e) {
        const childName = this.getAttribute('data-child-name') || 'this child';
        
        if (!confirm(`Are you sure you want to delete ${childName} and all related predictions? This action cannot be undone.`)) {
            e.preventDefault();
        }
    });
});

// Console log for debugging (can be removed in production)
console.log('Malaria Prediction System initialized');
console.log('Version: 1.0.0');
