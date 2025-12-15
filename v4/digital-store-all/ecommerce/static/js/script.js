// Cart count update
document.addEventListener('DOMContentLoaded', function() {
    const cartCount = document.querySelector('.cart-count');
    if (cartCount) {
        const count = cartCount.textContent;
        if (count > 0) {
            cartCount.style.display = 'inline-block';
        }
    }
});

// Modal close functionality
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('modal')) {
        e.target.classList.remove('show');
    }
});

// HTMX event handlers
document.addEventListener('htmx:afterRequest', function(evt) {
    if (evt.detail.target.id === 'cart-modal') {
        evt.detail.target.classList.add('show');
    }
    if (evt.detail.target.id === 'auth-modal') {
        evt.detail.target.classList.add('show');
    }
    if (evt.detail.target.id === 'product-modal') {
        evt.detail.target.classList.add('show');
    }
});

// Add to cart animation
document.addEventListener('htmx:afterSwap', function(evt) {
    if (evt.detail.target.classList.contains('add-to-cart-form')) {
        const button = evt.detail.target.querySelector('button');
        const originalText = button.innerHTML;
        button.innerHTML = '<i class="fas fa-check"></i> تمت الإضافة';
        button.disabled = true;
        
        setTimeout(() => {
            button.innerHTML = originalText;
            button.disabled = false;
        }, 2000);
    }
});

// Newsletter form
document.addEventListener('htmx:afterRequest', function(evt) {
    if (evt.detail.target.id === 'newsletter-message') {
        const form = document.querySelector('.newsletter-form');
        form.reset();
    }
});

// Product page scripts
document.addEventListener('DOMContentLoaded', function() {
    // Product image gallery
    const thumbnails = document.querySelectorAll('.thumbnail');
    const mainImage = document.getElementById('mainProductImage');
    
    if (thumbnails && mainImage) {
        thumbnails.forEach(thumb => {
            thumb.addEventListener('click', function() {
                const newSrc = this.src.replace('100x100', '600x600');
                mainImage.src = newSrc;
                
                thumbnails.forEach(t => t.classList.remove('active'));
                this.classList.add('active');
            });
        });
    }
    
    // Quantity selector
    const decreaseBtn = document.getElementById('decreaseQty');
    const increaseBtn = document.getElementById('increaseQty');
    const quantityInput = document.getElementById('quantity');
    const cartQuantity = document.getElementById('cartQuantity');
    
    if (decreaseBtn && increaseBtn && quantityInput && cartQuantity) {
        decreaseBtn.addEventListener('click', function() {
            let value = parseInt(quantityInput.value);
            if (value > 1) {
                value--;
                quantityInput.value = value;
                cartQuantity.value = value;
            }
        });
        
        increaseBtn.addEventListener('click', function() {
            let value = parseInt(quantityInput.value);
            if (value < 10) {
                value++;
                quantityInput.value = value;
                cartQuantity.value = value;
            }
        });
        
        quantityInput.addEventListener('change', function() {
            let value = parseInt(this.value);
            if (isNaN(value) || value < 1) value = 1;
            if (value > 10) value = 10;
            this.value = value;
            cartQuantity.value = value;
        });
    }
    
    // Product tabs
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanes = document.querySelectorAll('.tab-pane');
    
    if (tabBtns && tabPanes) {
        tabBtns.forEach(btn => {
            btn.addEventListener('click', function() {
                const targetTab = this.getAttribute('data-tab');
                
                tabBtns.forEach(b => b.classList.remove('active'));
                tabPanes.forEach(p => p.classList.remove('active'));
                
                this.classList.add('active');
                document.getElementById(targetTab).classList.add('active');
            });
        });
    }
});

// Auth modal functionality
document.addEventListener('DOMContentLoaded', function() {
    // Close auth modal when clicking outside
    document.getElementById('auth-modal').addEventListener('click', function(e) {
        if (e.target === this) {
            this.classList.remove('show');
        }
    });
    
    // Handle form submissions in modal
    const modalForms = document.querySelectorAll('#auth-modal form');
    modalForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            
            // Show loading state
            const submitBtn = this.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> جاري المعالجة...';
            submitBtn.disabled = true;
            
            // Simulate form submission
            setTimeout(() => {
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
                
                // Show success message
                const successMsg = document.createElement('div');
                successMsg.className = 'alert alert-success';
                successMsg.innerHTML = '<i class="fas fa-check-circle"></i> تمت العملية بنجاح!';
                this.parentNode.insertBefore(successMsg, this);
                
                // Close modal after success
                setTimeout(() => {
                    document.getElementById('auth-modal').classList.remove('show');
                    successMsg.remove();
                }, 2000);
            }, 1500);
        });
    });
});

// Form validation enhancements
document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        const inputs = form.querySelectorAll('.form-control');
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                if (this.value.trim() === '') {
                    this.classList.add('error');
                } else {
                    this.classList.remove('error');
                }
            });
            
            input.addEventListener('input', function() {
                this.classList.remove('error');
            });
        });
    });
});

// Password strength indicator
document.addEventListener('DOMContentLoaded', function() {
    const passwordInputs = document.querySelectorAll('input[type="password"]');
    passwordInputs.forEach(input => {
        if (input.id === 'password' || input.id === 'confirm_password') {
            input.addEventListener('input', function() {
                const password = this.value;
                const strength = calculatePasswordStrength(password);
                updatePasswordStrength(strength);
            });
        }
    });
});

function calculatePasswordStrength(password) {
    let strength = 0;
    if (password.length >= 8) strength++;
    if (password.match(/[a-z]+/)) strength++;
    if (password.match(/[A-Z]+/)) strength++;
    if (password.match(/[0-9]+/)) strength++;
    if (password.match(/[$@#&!]+/)) strength++;
    return strength;
}

function updatePasswordStrength(strength) {
    // This function can be expanded to show visual password strength indicator
    console.log('Password strength:', strength);
}


// Document ready
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl)
    });
    
    // Category dropdown hover effect
    const categoryLinks = document.querySelectorAll('.category-link');
    categoryLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            window.location.href = this.getAttribute('href');
        });
    });
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });
    
    // Add to cart animation
    const addToCartForms = document.querySelectorAll('.add-to-cart-form');
    addToCartForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const button = this.querySelector('button[type="submit"]');
            const originalText = button.innerHTML;
            
            button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> جاري الإضافة...';
            button.disabled = true;
            
            setTimeout(() => {
                button.innerHTML = '<i class="fas fa-check"></i> تمت الإضافة';
                
                setTimeout(() => {
                    button.innerHTML = originalText;
                    button.disabled = false;
                }, 2000);
            }, 1000);
        });
    });
});

// Add to cart notification
function showAddToCartNotification(productName) {
    const notification = document.createElement('div');
    notification.className = 'add-to-cart-notification';
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-check-circle"></i>
            <span>تمت إضافة "${productName}" إلى السلة</span>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.classList.add('show');
    }, 100);
    
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            notification.remove();
        }, 300);
    }, 3000);
}

// Add notification styles dynamically
const notificationStyles = document.createElement('style');
notificationStyles.textContent = `
    .add-to-cart-notification {
        position: fixed;
        top: 20px;
        right: 20px;
        background: var(--success-color);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        z-index: 9999;
        transform: translateX(400px);
        transition: transform 0.3s ease;
    }
    
    .add-to-cart-notification.show {
        transform: translateX(0);
    }
    
    .notification-content {
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .notification-content i {
        font-size: 1.2rem;
    }
`;
document.head.appendChild(notificationStyles);

// Enhanced notification system
function showNotification(message, type = 'success') {
    const container = document.getElementById('notification-container');
    if (!container) {
        const notificationContainer = document.createElement('div');
        notificationContainer.id = 'notification-container';
        notificationContainer.style.position = 'fixed';
        notificationContainer.style.top = '20px';
        notificationContainer.style.right = '20px';
        notificationContainer.style.zIndex = '9999';
        document.body.appendChild(notificationContainer);
    }
    
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
            <span>${message}</span>
        </div>
    `;
    
    container.appendChild(notification);
    
    // Trigger animation
    setTimeout(() => {
        notification.style.animation = 'slideIn 0.3s ease';
    }, 10);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => {
            notification.remove();
        }, 300);
    }, 5000);
}

// Show notifications for flashed messages
document.addEventListener('DOMContentLoaded', function() {
    const notifications = document.querySelectorAll('.notification');
    notifications.forEach(notification => {
        setTimeout(() => {
            notification.style.animation = 'slideIn 0.3s ease';
        }, 10);
        
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => {
                notification.remove();
            }, 300);
        }, 5000);
    });
});


// Enhanced search functionality
document.addEventListener('DOMContentLoaded', function() {
    const searchForm = document.querySelector('.search-form');
    if (searchForm) {
        const searchInput = searchForm.querySelector('input[name="q"]');
        let searchTimeout;
        
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                if (this.value.length > 2) {
                    searchForm.submit();
                }
            }, 500);
        });
    }
    
    // Price range validation
    const priceInputs = document.querySelectorAll('input[type="number"][name="min_price"], input[type="number"][name="max_price"]');
    priceInputs.forEach(input => {
        input.addEventListener('change', function() {
            const minPrice = parseFloat(document.querySelector('input[name="min_price"]').value) || 0;
            const maxPrice = parseFloat(document.querySelector('input[name="max_price"]').value) || Infinity;
            
            if (minPrice > maxPrice) {
                this.setCustomValidity('السعر الأدنى يجب أن يكون أقل من السعر الأقصى');
            } else {
                this.setCustomValidity('');
            }
        });
    });
});

// Auto-complete search suggestions
function showSearchSuggestions(query) {
    if (query.length < 2) return;
    
    // Fetch suggestions from server
    fetch(`/search-suggestions?q=${query}`)
        .then(response => response.json())
        .then(suggestions => {
            displaySearchSuggestions(suggestions);
        })
        .catch(error => {
            console.error('Error fetching search suggestions:', error);
        });
}

function displaySearchSuggestions(suggestions) {
    const searchContainer = document.querySelector('.search-container');
    let suggestionsBox = document.querySelector('.search-suggestions');
    
    if (!suggestionsBox) {
        suggestionsBox = document.createElement('div');
        suggestionsBox.className = 'search-suggestions';
        searchContainer.appendChild(suggestionsBox);
    }
    
    if (suggestions.length > 0) {
        suggestionsBox.innerHTML = suggestions.map(suggestion => `
            <div class="suggestion-item" onclick="selectSuggestion('${suggestion}')">
                <i class="fas fa-search"></i>
                ${suggestion}
            </div>
        `).join('');
        suggestionsBox.style.display = 'block';
    } else {
        suggestionsBox.style.display = 'none';
    }
}

function selectSuggestion(suggestion) {
    const searchInput = document.querySelector('.search-input');
    searchInput.value = suggestion;
    document.querySelector('.search-form').submit();
}

// Hide suggestions when clicking outside
document.addEventListener('click', function(e) {
    const suggestionsBox = document.querySelector('.search-suggestions');
    if (suggestionsBox && !e.target.closest('.search-container')) {
        suggestionsBox.style.display = 'none';
    }
});

// HTMX Configuration
htmx.config.globalViewTransitions = true;
htmx.config.useTemplateFragments = true;

// Enhanced HTMX event handlers
document.addEventListener('htmx:afterRequest', function(evt) {
    if (evt.detail.target.id === 'cart-modal') {
        evt.detail.target.classList.add('show');
    }
    if (evt.detail.target.id === 'auth-modal') {
        evt.detail.target.classList.add('show');
    }
    if (evt.detail.target.id === 'product-modal') {
        evt.detail.target.classList.add('show');
    }
});

// HTMX loading indicators
document.addEventListener('htmx:beforeRequest', function(evt) {
    const target = evt.detail.target;
    if (target.id === 'productsContainer') {
        target.innerHTML = '<div class="text-center py-5"><div class="spinner-border text-primary" role="status"><span class="visually-hidden">Loading...</span></div></div>';
    }
});

document.addEventListener('htmx:afterSettle', function(evt) {
    const target = evt.detail.target;
    if (target.id === 'productsContainer') {
        // Re-initialize any JavaScript components
        initializeProductCards();
    }
});

// Initialize product cards
function initializeProductCards() {
    const productCards = document.querySelectorAll('.product-card');
    productCards.forEach(card => {
        const quickViewBtn = card.querySelector('.quick-view');
        if (quickViewBtn) {
            quickViewBtn.addEventListener('click', function() {
                const productId = this.getAttribute('data-product-id');
                quickView(productId);
            });
        }
    });
}

// Quick view function
function quickView(productId) {
    fetch(`/product/quick/${productId}`)
        .then(response => response.text())
        .then(html => {
            document.getElementById('quickViewBody').innerHTML = html;
            const modal = new bootstrap.Modal(document.getElementById('quickViewModal'));
            modal.show();
        });
}

// Search suggestions
document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.querySelector('.search-input');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const query = this.value;
            if (query.length > 2) {
                fetch(`/search-suggestions?q=${query}`)
                    .then(response => response.json())
                    .then(suggestions => {
                        displaySearchSuggestions(suggestions);
                    });
            } else {
                hideSearchSuggestions();
            }
        });
    }
});

function displaySearchSuggestions(suggestions) {
    const suggestionsBox = document.querySelector('.search-suggestions');
    if (suggestions.length > 0) {
        suggestionsBox.innerHTML = suggestions.map(suggestion => `
            <div class="suggestion-item" onclick="selectSuggestion('${suggestion}')">
                <i class="fas fa-search"></i>
                ${suggestion}
            </div>
        `).join('');
        suggestionsBox.style.display = 'block';
    } else {
        hideSearchSuggestions();
    }
}

function hideSearchSuggestions() {
    const suggestionsBox = document.querySelector('.search-suggestions');
    if (suggestionsBox) {
        suggestionsBox.style.display = 'none';
    }
}

function selectSuggestion(suggestion) {
    const searchInput = document.querySelector('.search-input');
    searchInput.value = suggestion;
    document.querySelector('.search-form').submit();
}

// Hide suggestions when clicking outside
document.addEventListener('click', function(e) {
    const suggestionsBox = document.querySelector('.search-suggestions');
    if (suggestionsBox && !e.target.closest('.search-container')) {
        hideSearchSuggestions();
    }
});

// Add to cart with HTMX
document.addEventListener('htmx:afterSwap', function(evt) {
    if (evt.detail.target.classList.contains('add-to-cart-form')) {
        const button = evt.detail.target.querySelector('button[type="submit"]');
        const originalText = button.innerHTML;
        
        button.innerHTML = '<i class="fas fa-check"></i> تمت الإضافة';
        button.disabled = true;
        
        setTimeout(() => {
            button.innerHTML = originalText;
            button.disabled = false;
        }, 2000);
    }
});

// Modal management
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('modal')) {
        e.target.classList.remove('show');
    }
});

document.addEventListener('htmx:afterRequest', function(evt) {
    if (evt.detail.target.id === 'auth-modal') {
        evt.detail.target.classList.add('show');
    }
});

// Form validation
document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
        });
    });
});

// Initialize tooltips
var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
    return new bootstrap.Tooltip(tooltipTriggerEl);
});
