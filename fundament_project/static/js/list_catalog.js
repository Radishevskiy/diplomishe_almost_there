document.addEventListener('DOMContentLoaded', function() {
    // ========== УПРАВЛЕНИЕ ТОВАРАМИ ==========
    const showMoreBtn = document.getElementById('show-more-btn');
    const showLessBtn = document.getElementById('show-less-btn');
    const allProducts = document.querySelectorAll('#all-products .product-item');
    const initialShowCount = 8;
    const batchSize = 8;

    function getVisibleExtraCount() {
        let count = 0;
        allProducts.forEach((product, index) => {
            if (index >= initialShowCount && !product.classList.contains('hidden-product')) {
                count++;
            }
        });
        return count;
    }

    function getHiddenExtraCount() {
        let count = 0;
        allProducts.forEach((product, index) => {
            if (index >= initialShowCount && product.classList.contains('hidden-product')) {
                count++;
            }
        });
        return count;
    }

    function updateButtonsState() {
        if (!showMoreBtn || !showLessBtn) return;
        
        const totalProducts = allProducts.length;
        const visibleExtra = getVisibleExtraCount();
        const hiddenExtra = getHiddenExtraCount();
        
        if (totalProducts <= initialShowCount) {
            showMoreBtn.style.display = 'none';
            showLessBtn.style.display = 'none';
            return;
        }
        
        if (hiddenExtra > 0) {
            showMoreBtn.style.display = 'inline-block';
        } else {
            showMoreBtn.style.display = 'none';
        }
        
        if (visibleExtra > 0) {
            showLessBtn.style.display = 'inline-block';
            const willHide = Math.min(visibleExtra, batchSize);
            showLessBtn.innerHTML = `<i class="bi bi-chevron-up me-2"></i> Скрыть последние ${willHide}`;
        } else {
            showLessBtn.style.display = 'none';
        }
    }

    function showMoreProducts(e) {
        if (e) e.preventDefault();
        
        let shown = 0;
        for (let i = initialShowCount; i < allProducts.length && shown < batchSize; i++) {
            if (allProducts[i].classList.contains('hidden-product')) {
                allProducts[i].classList.remove('hidden-product');
                allProducts[i].classList.add('show');
                setTimeout(() => {
                    allProducts[i].classList.remove('show');
                }, 400);
                shown++;
            }
        }
        updateButtonsState();
    }

    function hideLastProducts(e) {
        if (e) e.preventDefault();
        
        let hidden = 0;
        for (let i = allProducts.length - 1; i >= initialShowCount && hidden < batchSize; i--) {
            if (!allProducts[i].classList.contains('hidden-product')) {
                allProducts[i].classList.add('hidden-product');
                hidden++;
            }
        }
        updateButtonsState();
        
        let lastVisible = null;
        for (let i = allProducts.length - 1; i >= 0; i--) {
            if (!allProducts[i].classList.contains('hidden-product')) {
                lastVisible = allProducts[i];
                break;
            }
        }
        
        if (lastVisible) {
            const pos = lastVisible.getBoundingClientRect().top + window.scrollY;
            window.scrollTo({ top: pos - 100, behavior: 'smooth' });
        }
    }

    function resetProductsState() {
        allProducts.forEach((product, index) => {
            if (index >= initialShowCount) {
                product.classList.add('hidden-product');
            } else {
                product.classList.remove('hidden-product');
            }
        });
        updateButtonsState();
    }

    if (allProducts.length > 0) resetProductsState();
    if (showMoreBtn) showMoreBtn.addEventListener('click', showMoreProducts);
    if (showLessBtn) showLessBtn.addEventListener('click', hideLastProducts);

    window.addEventListener('pageshow', () => resetProductsState());
    document.addEventListener('visibilitychange', () => !document.hidden && resetProductsState());

// ========== ЛОГИКА ПРОКРУТКИ ==========
function hasActiveFilters() {
    const searchValue = document.querySelector('input[name="search"]')?.value.trim() || '';
    const categorySelected = document.querySelector('input[name="category"]:not([value=""]):checked') !== null;
    const priceMin = document.querySelector('input[name="price_min"]')?.value;
    const priceMax = document.querySelector('input[name="price_max"]')?.value;
    const sortValue = document.querySelector('input[name="sort"]:checked')?.value;
    const hasSort = sortValue !== undefined && sortValue !== null;
    return searchValue !== '' || categorySelected || priceMin || priceMax || hasSort;
}

// Получаем данные из глобальной переменной, переданной из шаблона
const hasActiveFiltersOnPage = window.catalogData && window.catalogData.hasActiveFilters === true;
const scrollToParam = window.catalogData ? window.catalogData.scrollToParam : '';

if (scrollToParam === 'all-products' && hasActiveFiltersOnPage) {
    setTimeout(function() {
        const allProductsTitle = document.querySelector('#all-products h2');
        if (allProductsTitle) {
            const titlePosition = allProductsTitle.getBoundingClientRect().top + window.scrollY;
            window.scrollTo({ top: titlePosition - 100, behavior: 'smooth' });
        }
    }, 400);
}
    
    // ========== КНОПКА ПРИМЕНИТЬ ФИЛЬТРЫ ==========
    const applyButton = document.getElementById('apply-filters-btn');
    if (applyButton) {
        applyButton.addEventListener('click', function(e) {
            if (!hasActiveFilters()) {
                e.preventDefault();
                return;
            }
            const scrollToInputField = document.getElementById('scroll-to-input');
            if (scrollToInputField) {
                scrollToInputField.value = 'all-products';
            }
        });
    }
    
    // ========== КНОПКА СБРОСА ФИЛЬТРОВ ==========
    const resetButton = document.getElementById('reset-filters-btn');
    if (resetButton) {
        resetButton.addEventListener('click', function(e) {
            e.preventDefault();
            if (!hasActiveFilters()) return;
            
            const form = document.getElementById('filter-form');
            if (form) {
                const searchInput = document.querySelector('input[name="search"]');
                if (searchInput) searchInput.value = '';
                
                const priceMin = document.querySelector('input[name="price_min"]');
                const priceMax = document.querySelector('input[name="price_max"]');
                if (priceMin) priceMin.value = '';
                if (priceMax) priceMax.value = '';
                
                const sortRadios = document.querySelectorAll('input[name="sort"]');
                sortRadios.forEach(radio => {
                    radio.checked = false;
                    const parent = radio.closest('.filter-radio');
                    if (parent) parent.classList.remove('active');
                });
                
                document.querySelector('input[name="category"][value=""]').checked = true;
                document.querySelectorAll('input[name="category"]').forEach(radio => {
                    const parent = radio.closest('.filter-checkbox');
                    if (parent) {
                        if (radio.checked) parent.classList.add('active');
                        else parent.classList.remove('active');
                    }
                });
                
                document.getElementById('page-input').value = '1';
                const scrollToInputField = document.getElementById('scroll-to-input');
                if (scrollToInputField) {
                    scrollToInputField.value = 'all-products';
                }
                form.submit();
            }
        });
    }

    // ========== УПРАВЛЕНИЕ КАТЕГОРИЯМИ ==========
    const categoryItems = document.querySelectorAll('#categories .category-item');
    const initialCategoriesCount = 12;
    const categoriesBatchSize = 8;
    
    if (categoryItems.length > initialCategoriesCount) {
        categoryItems.forEach((item, index) => {
            if (index >= initialCategoriesCount) {
                item.classList.add('hidden-category');
            } else {
                item.classList.remove('hidden-category');
            }
        });
        
        const oldContainer = document.querySelector('#categories-button-container');
        if (oldContainer) oldContainer.remove();
        
        const categoriesSection = document.getElementById('categories');
        if (categoriesSection) {
            const buttonContainer = document.createElement('div');
            buttonContainer.id = 'categories-button-container';
            buttonContainer.className = 'col-12 text-center mt-4 mb-3';
            buttonContainer.innerHTML = `
                <button id="show-more-categories-btn" class="btn btn-primary categories-show-more-btn">
                    <i class="bi bi-chevron-down"></i> Больше категорий
                </button>
                <button id="show-less-categories-btn" class="btn btn-secondary categories-show-less-btn" style="display: none;">
                    <i class="bi bi-chevron-up"></i> Скрыть последние
                </button>
            `;
            categoriesSection.appendChild(buttonContainer);
        }
        
        const showMoreCatBtn = document.getElementById('show-more-categories-btn');
        const showLessCatBtn = document.getElementById('show-less-categories-btn');
        
        function updateCatButtonsState() {
            let visibleExtraCount = 0;
            categoryItems.forEach((item, index) => {
                if (index >= initialCategoriesCount && !item.classList.contains('hidden-category')) {
                    visibleExtraCount++;
                }
            });
            const hiddenExtraCount = categoryItems.length - initialCategoriesCount - visibleExtraCount;
            
            if (showMoreCatBtn) {
                showMoreCatBtn.style.display = hiddenExtraCount > 0 ? 'inline-block' : 'none';
            }
            if (showLessCatBtn) {
                if (visibleExtraCount > 0) {
                    const willHide = Math.min(visibleExtraCount, categoriesBatchSize);
                    showLessCatBtn.style.display = 'inline-block';
                    showLessCatBtn.innerHTML = `<i class="bi bi-chevron-up"></i> Скрыть последние ${willHide}`;
                } else {
                    showLessCatBtn.style.display = 'none';
                }
            }
        }
        
        function showMoreCategories() {
            let shown = 0;
            for (let i = initialCategoriesCount; i < categoryItems.length && shown < categoriesBatchSize; i++) {
                if (categoryItems[i].classList.contains('hidden-category')) {
                    categoryItems[i].classList.remove('hidden-category');
                    categoryItems[i].classList.add('show');
                    setTimeout(() => categoryItems[i].classList.remove('show'), 400);
                    shown++;
                }
            }
            updateCatButtonsState();
        }
        
        function showLessCategories() {
            let hidden = 0;
            for (let i = categoryItems.length - 1; i >= initialCategoriesCount && hidden < categoriesBatchSize; i--) {
                if (!categoryItems[i].classList.contains('hidden-category')) {
                    categoryItems[i].classList.add('hidden-category');
                    hidden++;
                }
            }
            updateCatButtonsState();
            
            let lastVisible = null;
            for (let i = categoryItems.length - 1; i >= 0; i--) {
                if (!categoryItems[i].classList.contains('hidden-category')) {
                    lastVisible = categoryItems[i];
                    break;
                }
            }
            
            if (lastVisible) {
                const pos = lastVisible.getBoundingClientRect().top + window.scrollY;
                window.scrollTo({ top: pos - 100, behavior: 'smooth' });
            }
        }
        
        if (showMoreCatBtn) showMoreCatBtn.addEventListener('click', showMoreCategories);
        if (showLessCatBtn) showLessCatBtn.addEventListener('click', showLessCategories);
        
        updateCatButtonsState();
    }

    // ========== УДАЛЕНИЕ ОТДЕЛЬНЫХ ФИЛЬТРОВ ==========
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('remove-filter')) {
            e.preventDefault();
            const filterType = e.target.getAttribute('data-filter');
            const form = document.getElementById('filter-form');
            if (!form) return;
            
            if (filterType === 'search') {
                document.querySelector('input[name="search"]').value = '';
            } 
            else if (filterType === 'category') {
                document.querySelector('input[name="category"][value=""]').checked = true;
                document.querySelectorAll('input[name="category"]').forEach(radio => {
                    const parent = radio.closest('.filter-checkbox');
                    if (parent) {
                        if (radio.checked) parent.classList.add('active');
                        else parent.classList.remove('active');
                    }
                });
            }
            else if (filterType === 'price') {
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
            
            const scrollToInputField = document.getElementById('scroll-to-input');
            if (scrollToInputField) {
                scrollToInputField.value = 'all-products';
            }
            form.submit();
        }
    });
    
    // ========== ПЛАВНЫЙ АККОРДЕОН ДЛЯ ФИЛЬТРОВ ==========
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
    
    // ========== ВИЗУАЛЬНОЕ СОСТОЯНИЕ РАДИО-КНОПОК ==========
    const radioButtons = document.querySelectorAll('input[type="radio"]');
    radioButtons.forEach(radio => {
        radio.addEventListener('change', function() {
            const groupName = this.getAttribute('name');
            document.querySelectorAll(`input[name="${groupName}"]`).forEach(r => {
                const parent = r.closest('.filter-checkbox, .filter-radio');
                if (parent) parent.classList.remove('active');
            });
            
            const parent = this.closest('.filter-checkbox, .filter-radio');
            if (parent) parent.classList.add('active');
        });
    });
    
    document.querySelectorAll('input[type="radio"]:checked').forEach(radio => {
        const parent = radio.closest('.filter-checkbox, .filter-radio');
        if (parent) parent.classList.add('active');
    });

// Дополнительная проверка после загрузки страницы
(function() {
    const urlParams = new URLSearchParams(window.location.search);
    const scrollTo = urlParams.get('scroll_to');
    
    if (scrollTo === 'all-products') {
        setTimeout(function() {
            const allProductsTitle = document.querySelector('#all-products h2');
            if (allProductsTitle) {
                const titlePosition = allProductsTitle.getBoundingClientRect().top + window.scrollY;
                window.scrollTo({ top: titlePosition - 100, behavior: 'smooth' });
            }
            // Убираем параметр из URL, чтобы при обновлении не скроллило снова
            urlParams.delete('scroll_to');
            const newUrl = window.location.pathname + (urlParams.toString() ? '?' + urlParams.toString() : '');
            window.history.replaceState({}, '', newUrl);
        }, 400);
    }
})();
});