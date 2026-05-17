document.addEventListener('DOMContentLoaded', function() {
    // ========== ФИЛЬТРЫ ==========
    const applyButton = document.getElementById('apply-filters-btn');
    const resetButton = document.getElementById('reset-filters-btn');
    const filterForm = document.getElementById('filter-form');
    const pageInput = document.getElementById('page-input');
    
    function hasActiveFilters() {
        const sortValue = document.querySelector('input[name="sort"]:checked')?.value;
        const priceMin = document.querySelector('input[name="price_min"]').value;
        const priceMax = document.querySelector('input[name="price_max"]').value;
        const hasSort = sortValue !== undefined && sortValue !== null;
        const hasPrice = (priceMin !== '' && priceMin !== null) || (priceMax !== '' && priceMax !== null);
        return hasSort || hasPrice;
    }
    
    if (applyButton) {
        applyButton.addEventListener('click', function(e) {
            if (!hasActiveFilters()) {
                e.preventDefault();
                return;
            }
            pageInput.value = '1';
        });
    }
    
    if (resetButton) {
        resetButton.addEventListener('click', function(e) {
            e.preventDefault();
            if (!hasActiveFilters()) return;
            
            const sortRadios = document.querySelectorAll('input[name="sort"]');
            sortRadios.forEach(radio => {
                radio.checked = false;
                const parent = radio.closest('.filter-radio');
                if (parent) parent.classList.remove('active');
            });
            
            const priceMin = document.querySelector('input[name="price_min"]');
            const priceMax = document.querySelector('input[name="price_max"]');
            if (priceMin) priceMin.value = '';
            if (priceMax) priceMax.value = '';
            
            pageInput.value = '1';
            filterForm.submit();
        });
    }
    
    const paginationLinks = document.querySelectorAll('.pagination a');
    paginationLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const url = new URL(this.href);
            const page = url.searchParams.get('page');
            pageInput.value = page;
            filterForm.submit();
        });
    });
    
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('remove-filter')) {
            e.preventDefault();
            const filterType = e.target.getAttribute('data-filter');
            const form = document.getElementById('filter-form');
            if (!form) return;
            
            if (filterType === 'price') {
                document.querySelector('input[name="price_min"]').value = '';
                document.querySelector('input[name="price_max"]').value = '';
            }
            else if (filterType === 'sort') {
                const sortRadios = document.querySelectorAll('input[name="sort"]');
                sortRadios.forEach(radio => {
                    radio.checked = false;
                    const parent = radio.closest('.filter-radio');
                    if (parent) parent.classList.remove('active');
                });
            }
            
            pageInput.value = '1';
            form.submit();
        }
    });
    
    function initFilterAccordion() {
        const accordionButtons = document.querySelectorAll('#filterAccordion .accordion-button');
        
        accordionButtons.forEach((button) => {
            const parent = button.closest('.accordion-item');
            const collapse = parent ? parent.querySelector('.accordion-collapse') : null;
            if (!collapse) return;
            
            requestAnimationFrame(() => {
                collapse.style.maxHeight = collapse.scrollHeight + 'px';
                collapse.style.maxHeight = '0';
                collapse.classList.remove('show');
                button.classList.add('collapsed');
            });
            
            button.addEventListener('click', function(e) {
                e.preventDefault();
                e.stopPropagation();
                
                const isExpanded = collapse.classList.contains('show');
                
                if (isExpanded) {
                    collapse.style.maxHeight = '0';
                    collapse.classList.remove('show');
                    this.classList.add('collapsed');
                } else {
                    accordionButtons.forEach(otherButton => {
                        if (otherButton !== button) {
                            const otherParent = otherButton.closest('.accordion-item');
                            const otherCollapse = otherParent ? otherParent.querySelector('.accordion-collapse') : null;
                            if (otherCollapse && otherCollapse.classList.contains('show')) {
                                otherCollapse.style.maxHeight = '0';
                                otherCollapse.classList.remove('show');
                                otherButton.classList.add('collapsed');
                            }
                        }
                    });
                    
                    collapse.classList.add('show');
                    this.classList.remove('collapsed');
                    collapse.style.maxHeight = collapse.scrollHeight + 'px';
                }
            });
        });
    }
    
    initFilterAccordion();
    
    const radioButtons = document.querySelectorAll('input[type="radio"]');
    radioButtons.forEach(radio => {
        radio.addEventListener('change', function() {
            const groupName = this.getAttribute('name');
            document.querySelectorAll(`input[name="${groupName}"]`).forEach(r => {
                const parent = r.closest('.filter-radio');
                if (parent) parent.classList.remove('active');
            });
            const parent = this.closest('.filter-radio');
            if (parent) parent.classList.add('active');
        });
    });
    
    document.querySelectorAll('input[type="radio"]:checked').forEach(radio => {
        const parent = radio.closest('.filter-radio');
        if (parent) parent.classList.add('active');
    });
});