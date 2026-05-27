/**
 * College Canteen - Ultimate Interactive Script
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // 1. DARK MODE TOGGLE
    const body = document.body;
    const darkModeBtn = document.getElementById('dark-mode-toggle');
    
    // Check for saved preference
    if (localStorage.getItem('theme') === 'dark') {
        body.classList.add('dark-theme');
    }

    if (darkModeBtn) {
        darkModeBtn.addEventListener('click', () => {
            body.classList.toggle('dark-theme');
            const theme = body.classList.contains('dark-theme') ? 'dark' : 'light';
            localStorage.setItem('theme', theme);
        });
    }

    // 2. LIVE SEARCH (INSTANT FILTERING)
    const searchInput = document.getElementById('live-search');
    const foodCards = document.querySelectorAll('.food-card');

    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            const term = e.target.value.toLowerCase();
            foodCards.forEach(card => {
                const name = card.querySelector('h3').innerText.toLowerCase();
                if (name.includes(term)) {
                    card.style.display = 'flex';
                    card.style.opacity = '1';
                } else {
                    card.style.display = 'none';
                    card.style.opacity = '0';
                }
            });
        });
    }

    // 3. TOAST NOTIFICATIONS
    window.showToast = function(message) {
        const toast = document.createElement('div');
        toast.className = 'toast-notification';
        toast.innerText = message;
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.classList.add('show');
            setTimeout(() => {
                toast.classList.remove('show');
                setTimeout(() => toast.remove(), 500);
            }, 3000);
        }, 100);
    };

    // 4. API-BASED CART ADD (NO RELOAD)
    const addToCartBtns = document.querySelectorAll('.add-to-cart-api');
    addToCartBtns.forEach(btn => {
        btn.addEventListener('click', async (e) => {
            e.preventDefault();
            const foodId = btn.dataset.id;
            const response = await fetch(`/api/cart/add/${foodId}`);
            const data = await response.json();
            
            if (data.success) {
                showToast(`Added ${btn.dataset.name} to cart!`);
                updateCartCount(data.cart_count);
                updateCartSidebar(data.cart);
            } else {
                showToast(data.error);
            }
        });
    });

    function updateCartCount(count) {
        const counts = document.querySelectorAll('.cart-count');
        counts.forEach(c => c.innerText = count);
    }

    // 5. SLIDE-OUT CART SIDEBAR
    const cartSidebar = document.getElementById('cart-sidebar');
    const openCartBtn = document.getElementById('open-cart');
    const closeCartBtn = document.getElementById('close-cart');

    if (openCartBtn && cartSidebar) {
        openCartBtn.addEventListener('click', (e) => {
            e.preventDefault();
            cartSidebar.classList.add('open');
        });
    }
    if (closeCartBtn) {
        closeCartBtn.addEventListener('click', () => cartSidebar.classList.remove('open'));
    }

    // 6. AUTO-REFRESH FOR "READY" ALERTS
    if (document.querySelector('.customer-dashboard-check')) {
        setInterval(async () => {
            const res = await fetch('/api/check-status');
            const data = await res.json();
            if (data.ready > 0) {
                const alertBox = document.getElementById('ready-alert-box');
                if (alertBox) {
                    alertBox.style.display = 'block';
                    alertBox.querySelector('.ready-count').innerText = data.ready;
                }
            }
        }, 10000); // Check every 10 seconds
    }

    // 7. ANIMATED STATS (COUNT UP)
    const statValues = document.querySelectorAll('.stat-value-animate');
    statValues.forEach(val => {
        const target = parseFloat(val.dataset.target);
        let current = 0;
        const increment = target / 50;
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                val.innerText = target.toLocaleString();
                clearInterval(timer);
            } else {
                val.innerText = Math.floor(current).toLocaleString();
            }
        }, 30);
    });

    // 8. CONFETTI BURST (On checkout form submit)
    const checkoutForm = document.getElementById('checkout-form');
    if (checkoutForm) {
        checkoutForm.addEventListener('submit', () => {
            createConfetti();
        });
    }

    function createConfetti() {
        for (let i = 0; i < 50; i++) {
            const confetti = document.createElement('div');
            confetti.className = 'confetti';
            confetti.style.left = Math.random() * 100 + 'vw';
            confetti.style.backgroundColor = Math.random() > 0.5 ? '#c40000' : '#ffffff';
            confetti.style.animationDuration = (Math.random() * 3 + 2) + 's';
            document.body.appendChild(confetti);
            setTimeout(() => confetti.remove(), 5000);
        }
    }

});
