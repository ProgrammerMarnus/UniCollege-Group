/**
 * College Canteen - Frontend Logic
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // 1. DELETE CONFIRMATION
    // Add this to any link with a "delete" in the URL or a specific class
    const deleteButtons = document.querySelectorAll('a[href*="delete"]');
    
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const confirmed = confirm("Are you sure you want to delete this? This action cannot be undone.");
            if (!confirmed) {
                e.preventDefault(); // Stop the link from working
            }
        });
    });

    // 2. LIVE ORDER CALCULATION (If on the place_order page)
    const qtyInput = document.getElementById('quantity');
    const totalDisplay = document.getElementById('total-display');
    
    // We get the price from a data attribute if we want to be fancy, 
    // but for now, we'll check if the elements exist first
    if (qtyInput && totalDisplay) {
        // Find the price in the text (e.g., "Price: R25.00")
        const priceText = document.querySelector('.price, strong').innerText;
        const price = parseFloat(priceText.replace('R', ''));

        qtyInput.addEventListener('input', function() {
            const qty = parseInt(qtyInput.value) || 0;
            const total = (qty * price).toFixed(2);
            totalDisplay.innerHTML = `Total to Pay: <strong style="color: #c40000;">R${total}</strong>`;
        });
    }

    // 3. SEARCH BAR POLISH
    const searchInput = document.querySelector('.search-form input');
    if (searchInput) {
        searchInput.addEventListener('focus', function() {
            this.parentElement.style.boxShadow = '0 0 10px rgba(196, 0, 0, 0.3)';
        });
        searchInput.addEventListener('blur', function() {
            this.parentElement.style.boxShadow = 'none';
        });
    }

    // 4. AUTO-HIDE ALERTS (Optional feature for the future)
    const badges = document.querySelectorAll('.badge');
    badges.forEach(badge => {
        badge.style.transition = '0.3s';
        badge.addEventListener('mouseenter', () => {
            badge.style.transform = 'scale(1.1)';
        });
        badge.addEventListener('mouseleave', () => {
            badge.style.transform = 'scale(1)';
        });
    });

});
