// Main JavaScript for BrickShop
document.addEventListener('DOMContentLoaded', function () {
    console.log('BrickShop loaded');

    // main.js
    function initBackToTop() {
        const btn = document.getElementById('backToTopBtn');

        if (!btn) {
            console.log("Error: Button with ID 'backToTopBtn' not found.");
            return;
        }

        window.addEventListener('scroll', function () {
            // Log the scroll position to the console to see if it's working
            if (window.scrollY > 300) {
                btn.classList.add('show');
            } else {
                btn.classList.remove('show');
            }
        });

        btn.addEventListener('click', function () {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // Run the function after the page loads
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initBackToTop);
    } else {
        initBackToTop();
    }

    // Wishlist functionality
    document.addEventListener('click', function (e) {
        if (e.target.classList.contains('wishlist-toggle') ||
            e.target.closest('.wishlist-toggle')) {
            e.preventDefault();
            const button = e.target.classList.contains('wishlist-toggle') ?
                e.target : e.target.closest('.wishlist-toggle');

            const brickId = button.dataset.brickId;
            const isInWishlist = button.classList.contains('active');

            if (isInWishlist) {
                removeFromWishlist(brickId, button);
            } else {
                addToWishlist(brickId, button);
            }
        }
    });

    // Quantity controls
    document.querySelectorAll('.quantity-btn').forEach(button => {
        button.addEventListener('click', function () {
            const input = this.parentElement.querySelector('.quantity-input');
            const currentValue = parseInt(input.value) || 1;

            if (this.classList.contains('minus')) {
                if (currentValue > 1) {
                    input.value = currentValue - 1;
                }
            } else {
                input.value = currentValue + 1;
            }

            // Trigger change event
            input.dispatchEvent(new Event('change'));
        });
    });

    // Image zoom
    document.querySelectorAll('.product-image').forEach(image => {
        image.addEventListener('click', function () {
            const modal = document.createElement('div');
            modal.style.cssText = `
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.9);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 9999;
                cursor: zoom-out;
            `;

            const img = document.createElement('img');
            img.src = this.src;
            img.style.cssText = `
                max-width: 90%;
                max-height: 90%;
                object-fit: contain;
            `;

            modal.appendChild(img);
            document.body.appendChild(modal);

            modal.addEventListener('click', function () {
                document.body.removeChild(modal);
            });
        });
    });
});

// Wishlist functions
function addToWishlist(brickId, button) {
    fetch(`/wishlist/add/${brickId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/json',
        },
        credentials: 'same-origin'
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                button.classList.add('active');
                button.innerHTML = '<i class="fas fa-heart text-danger"></i>';
                updateWishlistCount(data.wishlist_count);
                showToast(data.message, 'success');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showToast('Error adding to wishlist', 'error');
        });
}

function removeFromWishlist(brickId, button) {
    fetch(`/wishlist/remove/${brickId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/json',
        },
        credentials: 'same-origin'
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                button.classList.remove('active');
                button.innerHTML = '<i class="far fa-heart"></i>';
                updateWishlistCount(data.wishlist_count);
                showToast(data.message, 'info');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showToast('Error removing from wishlist', 'error');
        });
}

function updateWishlistCount(count) {
    const wishlistCountEl = document.querySelector('.wishlist-count');
    if (wishlistCountEl) {
        wishlistCountEl.textContent = count;
        if (count > 0) {
            wishlistCountEl.style.display = 'inline-block';
        } else {
            wishlistCountEl.style.display = 'none';
        }
    }
}

function showToast(message, type = 'info') {
    // Create toast container if it doesn't exist
    let toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
        toastContainer.style.zIndex = '9999';
        document.body.appendChild(toastContainer);
    }

    const toastId = 'toast-' + Date.now();
    const toast = document.createElement('div');
    toast.id = toastId;
    toast.className = `toast align-items-center text-white bg-${type === 'success' ? 'success' : 'danger'} border-0`;
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');

    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;

    toastContainer.appendChild(toast);

    // Initialize Bootstrap toast
    const bsToast = new bootstrap.Toast(toast, {
        autohide: true,
        delay: 3000
    });
    bsToast.show();

    toast.addEventListener('hidden.bs.toast', function () {
        toast.remove();
    });
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}