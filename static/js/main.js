document.addEventListener('DOMContentLoaded', () => {

    // ── 1. Category Filter (Fetch API) ──────────────────────────────
    const categoryPills = document.querySelectorAll('.category-strip .pill');
    const productGrid = document.querySelector('.product-grid');

    const scrollToProducts = () => {
        if (!productGrid) return;
        productGrid.scrollIntoView({ behavior: 'smooth', block: 'start' });
    };

    // Category pill clicks should reload the page normally.
    // Auto-scroll disabled.

    // ── 2. Quantity Selector (Product Detail Page) ────────────────
    const qtyInput = document.querySelector('.qty-input');
    const btnMinus = document.querySelector('.qty-minus');
    const btnPlus = document.querySelector('.qty-plus');

    if (qtyInput && btnMinus && btnPlus) {
        btnMinus.addEventListener('click', () => {
            let val = parseInt(qtyInput.value) || 1;
            if (val > 1) qtyInput.value = val - 1;
        });

        btnPlus.addEventListener('click', () => {
            let val = parseInt(qtyInput.value) || 1;
            let max = parseInt(qtyInput.getAttribute('max')) || 99;
            if (val < max) qtyInput.value = val + 1;
        });
    }

    // ── 3. Product Card Data Attributes (for JS filters if needed) ─
    const cards = Array.from(document.querySelectorAll('.product-card'));
    cards.forEach(card => {
        const category = card.querySelector('.card-category');
        if (category && !card.dataset.genre) {
            card.dataset.genre = category.textContent.trim().toLowerCase();
        }
        const price = card.querySelector('.card-price');
        if (price && !card.dataset.price) {
            const val = parseFloat(price.textContent.replace(/[^0-9.]/g, '')) || 0;
            card.dataset.price = val.toString();
        }
    });

    // ── 4. Client-side Filters (if filter panel exists) ───────────
    const genreInputs = document.querySelectorAll('[data-filter-genre]');
    const priceMinInput = document.getElementById('price-min');
    const priceMaxInput = document.getElementById('price-max');

    const applyFilters = () => {
        const activeGenres = Array.from(genreInputs)
            .filter(input => input.checked)
            .map(input => input.value);
        const minPrice = priceMinInput && priceMinInput.value !== ''
            ? parseFloat(priceMinInput.value)
            : -Infinity;
        const maxPrice = priceMaxInput && priceMaxInput.value !== ''
            ? parseFloat(priceMaxInput.value)
            : Infinity;

        cards.forEach(card => {
            const cardGenre = card.dataset.genre || '';
            const cardPrice = parseFloat(card.dataset.price || '0');
            const genreMatch = activeGenres.length === 0 || activeGenres.includes(cardGenre);
            const priceMatch = cardPrice >= minPrice && cardPrice <= maxPrice;
            card.style.display = genreMatch && priceMatch ? '' : 'none';
        });
    };

    genreInputs.forEach(input => input.addEventListener('change', applyFilters));
    if (priceMinInput) priceMinInput.addEventListener('input', applyFilters);
    if (priceMaxInput) priceMaxInput.addEventListener('input', applyFilters);

    // ── 5. Sort Dropdown ────────────────────────────────────────────
    const sortSelect = document.getElementById('sort-select');
    if (sortSelect) {
        sortSelect.addEventListener('change', () => {
            const grid = document.querySelector('.product-grid');
            if (!grid) return;
            const sorted = [...cards].sort((a, b) => {
                const ap = parseFloat(a.dataset.price || '0');
                const bp = parseFloat(b.dataset.price || '0');
                if (sortSelect.value === 'price-asc') return ap - bp;
                if (sortSelect.value === 'price-desc') return bp - ap;
                return 0;
            });
            sorted.forEach(card => grid.appendChild(card));
        });
    }

    // ── 6. Search Result Badge ────────────────────────────────────
    const resultBadge = document.getElementById('result-badge');
    const searchTitle = document.querySelector('.search-title');
    if (resultBadge && searchTitle) {
        const match = searchTitle.textContent.match(/\d+/);
        const count = match ? match[0] : '0';
        resultBadge.textContent = `${count} RESULTS`;
    }

});