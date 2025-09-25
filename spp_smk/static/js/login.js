// login.js - Enhanced login functionality with robust show password
// Place this file in static/js/login.js

document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Login page initialized');
    
    // Get DOM elements with multiple fallback methods
    const loginForm = document.getElementById('loginForm');
    const submitButton = loginForm ? loginForm.querySelector('.btn-primary') : null;
    const usernameInput = document.getElementById('username');
    const passwordInput = document.getElementById('password');
    const togglePassword = document.getElementById('togglePassword');
    
    // Debug: Check if elements are found
    console.log('📋 Elements found:', {
        loginForm: !!loginForm,
        submitButton: !!submitButton,
        usernameInput: !!usernameInput,
        passwordInput: !!passwordInput,
        togglePassword: !!togglePassword
    });
    
    // ========================================
    // ROBUST SHOW/HIDE PASSWORD FUNCTIONALITY
    // ========================================
    function setupShowPassword() {
        console.log('🔧 Setting up show/hide password functionality');
        
        if (!togglePassword) {
            console.error('❌ togglePassword element not found');
            return;
        }
        
        if (!passwordInput) {
            console.error('❌ passwordInput element not found');
            return;
        }
        
        console.log('✅ Both password elements found, adding event listeners');
        
        // Main toggle function
        function togglePasswordVisibility() {
            console.log('🔄 togglePasswordVisibility called');
            
            try {
                const currentType = passwordInput.getAttribute('type') || passwordInput.type;
                console.log('📝 Current password type:', currentType);
                
                const newType = currentType === 'password' ? 'text' : 'password';
                console.log('📝 New password type will be:', newType);
                
                // Change input type with multiple methods for compatibility
                passwordInput.setAttribute('type', newType);
                passwordInput.type = newType;
                
                // Verify the change
                const actualType = passwordInput.type;
                console.log('📝 Actual password type after change:', actualType);
                
                // Update button text and visual state
                if (actualType === 'password') {
                    togglePassword.textContent = 'Show';
                    togglePassword.classList.remove('hide');
                    togglePassword.setAttribute('aria-label', 'Show password');
                    console.log('👁️ Button state: SHOW');
                } else {
                    togglePassword.textContent = 'Hide';
                    togglePassword.classList.add('hide');
                    togglePassword.setAttribute('aria-label', 'Hide password');
                    console.log('🙈 Button state: HIDE');
                }
                
                console.log('✅ Password toggle completed successfully');
                
                // Optional: Focus back to password input
                passwordInput.focus();
                
            } catch (error) {
                console.error('❌ Error in togglePasswordVisibility:', error);
            }
        }
        
        // Event listeners with multiple methods
        
        // Method 1: addEventListener (modern)
        togglePassword.addEventListener('click', function(e) {
            e.preventDefault();
            console.log('🖱️ Button clicked via addEventListener');
            togglePasswordVisibility();
        });
        
        // Method 2: onclick (fallback)
        togglePassword.onclick = function(e) {
            e.preventDefault();
            console.log('🖱️ Button clicked via onclick (fallback)');
            togglePasswordVisibility();
        };
        
        // Method 3: Direct function assignment (last resort)
        if (!togglePassword.onclick) {
            console.log('⚠️ Using direct function assignment as last resort');
            togglePassword.onclick = togglePasswordVisibility;
        }
        
        // Keyboard support
        togglePassword.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                console.log('⌨️ Button activated via keyboard:', e.key);
                togglePasswordVisibility();
            }
        });
        
        // Touch support for mobile
        togglePassword.addEventListener('touchend', function(e) {
            e.preventDefault();
            console.log('📱 Button touched on mobile');
            togglePasswordVisibility();
        });
        
        // Make button accessible
        togglePassword.setAttribute('tabindex', '0');
        togglePassword.setAttribute('role', 'button');
        togglePassword.setAttribute('aria-label', 'Show password');
        
        // Keyboard shortcut: Ctrl+Shift+H
        document.addEventListener('keydown', function(e) {
            if (e.ctrlKey && e.shiftKey && e.key === 'H' && 
                document.activeElement === passwordInput) {
                e.preventDefault();
                console.log('⌨️ Keyboard shortcut used: Ctrl+Shift+H');
                togglePasswordVisibility();
            }
        });
        
        // Test the functionality after setup
        console.log('🧪 Testing show password functionality in 2 seconds...');
        setTimeout(() => {
            console.log('🤖 Auto-testing password toggle...');
            togglePasswordVisibility();
            setTimeout(() => {
                togglePasswordVisibility(); // Toggle back
            }, 1000);
        }, 2000);
        
        console.log('✅ Show password setup completed');
    }
    
    // Initialize show password with delay to ensure DOM is ready
    if (togglePassword && passwordInput) {
        setupShowPassword();
    } else {
        // Retry after a short delay
        setTimeout(() => {
            const retryToggle = document.getElementById('togglePassword');
            const retryPassword = document.getElementById('password');
            if (retryToggle && retryPassword) {
                console.log('🔄 Retrying show password setup...');
                setupShowPassword();
            } else {
                console.error('❌ Show password elements still not found after retry');
            }
        }, 500);
    }
    
    // ========================================
    // FORM VALIDATION
    // ========================================
    function validateForm() {
        if (!usernameInput || !passwordInput) return true;
        
        let isValid = true;
        const username = usernameInput.value.trim();
        const password = passwordInput.value.trim();
        
        // Remove existing errors
        document.querySelectorAll('.field-error').forEach(error => error.remove());
        document.querySelectorAll('.form-input').forEach(input => {
            input.classList.remove('error');
        });
        
        // Validate username
        if (!username) {
            showFieldError(usernameInput, 'Username tidak boleh kosong');
            isValid = false;
        } else if (username.length < 3) {
            showFieldError(usernameInput, 'Username minimal 3 karakter');
            isValid = false;
        }
        
        // Validate password
        if (!password) {
            showFieldError(passwordInput, 'Password tidak boleh kosong');
            isValid = false;
        } else if (password.length < 4) {
            showFieldError(passwordInput, 'Password minimal 4 karakter');
            isValid = false;
        }
        
        return isValid;
    }
    
    function showFieldError(input, message) {
        input.classList.add('error');
        const errorDiv = document.createElement('div');
        errorDiv.className = 'field-error';
        errorDiv.innerHTML = `<small>${message}</small>`;
        input.parentNode.appendChild(errorDiv);
    }
    
    // ========================================
    // FORM SUBMISSION
    // ========================================
    if (loginForm && submitButton) {
        loginForm.addEventListener('submit', function(e) {
            console.log('📤 Form submission started');
            
            // Validate form
            if (!validateForm()) {
                e.preventDefault();
                console.log('❌ Form validation failed');
                return;
            }
            
            // Add loading state
            submitButton.classList.add('loading');
            submitButton.disabled = true;
            
            const originalText = submitButton.textContent;
            submitButton.textContent = '';
            
            console.log('⏳ Form submitted, loading state activated');
            
            // Reset after timeout (fallback)
            setTimeout(() => {
                if (submitButton.classList.contains('loading')) {
                    submitButton.classList.remove('loading');
                    submitButton.disabled = false;
                    submitButton.textContent = originalText;
                    console.log('🔄 Loading state reset after timeout');
                }
            }, 15000);
        });
    }
    
    // ========================================
    // REAL-TIME VALIDATION
    // ========================================
    if (usernameInput) {
        usernameInput.addEventListener('input', function() {
            this.classList.remove('error');
            const errorDiv = this.parentNode.querySelector('.field-error');
            if (errorDiv) errorDiv.remove();
        });
    }
    
    if (passwordInput) {
        passwordInput.addEventListener('input', function() {
            this.classList.remove('error');
            const errorDiv = this.parentNode.querySelector('.field-error');
            if (errorDiv) errorDiv.remove();
        });
    }
    
    // ========================================
    // AUTO-HIDE ALERTS
    // ========================================
    const alerts = document.querySelectorAll('.alert');
    console.log('📢 Found alerts:', alerts.length);
    
    alerts.forEach((alert, index) => {
        setTimeout(() => {
            if (alert.parentNode) {
                alert.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
                alert.style.opacity = '0';
                alert.style.transform = 'translateY(-10px)';
                
                setTimeout(() => {
                    if (alert.parentNode) {
                        alert.remove();
                    }
                }, 300);
            }
        }, 5000 + (index * 500));
    });
    
    // ========================================
    // KEYBOARD SHORTCUTS
    // ========================================
    document.addEventListener('keydown', function(e) {
        // Enter in username field focuses password
        if (e.key === 'Enter' && document.activeElement === usernameInput && passwordInput) {
            e.preventDefault();
            passwordInput.focus();
        }
        
        // Ctrl+Enter submits form
        if (e.ctrlKey && e.key === 'Enter' && loginForm) {
            e.preventDefault();
            loginForm.requestSubmit();
        }
    });
    
    // ========================================
    // FOCUS MANAGEMENT
    // ========================================
    if (usernameInput && !usernameInput.value) {
        usernameInput.focus();
    } else if (passwordInput && !passwordInput.value) {
        passwordInput.focus();
    }
    
    // ========================================
    // GLOBAL DEBUG FUNCTIONS
    // ========================================
    window.debugLogin = {
        testShowPassword: function() {
            console.log('🔧 Manual show password test');
            const btn = document.getElementById('togglePassword');
            if (btn) {
                btn.click();
            } else {
                console.error('❌ Toggle button not found');
            }
        },
        checkElements: function() {
            console.log('🔍 Element check:', {
                togglePassword: !!document.getElementById('togglePassword'),
                passwordInput: !!document.getElementById('password'),
                passwordType: document.getElementById('password')?.type
            });
        }
    };
    
    console.log('✅ Login page setup completed');
    console.log('🔧 Debug commands: window.debugLogin.testShowPassword() | window.debugLogin.checkElements()');
});