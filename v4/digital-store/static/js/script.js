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
