// static/js/news-list.js
// JavaScript для страницы новостей с фильтрацией

(function() {
    'use strict';
    
// ========== УПРАВЛЕНИЕ НОВОСТЯМИ ==========
const loadMoreBtn = document.getElementById('load-more-btn');
const hideLastBtn = document.getElementById('hide-last-btn');
const allNews = document.querySelectorAll('#news-container .news-item');
const initialShowCount = 12;
const batchSize = 9;

function getVisibleExtraCount() {
    let count = 0;
    allNews.forEach((news, index) => {
        if (index >= initialShowCount && !news.classList.contains('hidden-news')) {
            count++;
        }
    });
    return count;
}

function getHiddenExtraCount() {
    let count = 0;
    allNews.forEach((news, index) => {
        if (index >= initialShowCount && news.classList.contains('hidden-news')) {
            count++;
        }
    });
    return count;
}

function updateButtonsState() {
    if (!loadMoreBtn || !hideLastBtn) return;
    
    const totalNews = allNews.length;
    const visibleExtra = getVisibleExtraCount();
    const hiddenExtra = getHiddenExtraCount();
    
    if (totalNews <= initialShowCount) {
        loadMoreBtn.style.display = 'none';
        hideLastBtn.style.display = 'none';
        return;
    }
    
    if (hiddenExtra > 0) {
        loadMoreBtn.style.display = 'inline-block';
    } else {
        loadMoreBtn.style.display = 'none';
    }
    
    if (visibleExtra > 0) {
        hideLastBtn.style.display = 'inline-block';
        hideLastBtn.innerHTML = `<i class="bi bi-chevron-up me-2"></i> Скрыть последние ${visibleExtra}`;
    } else {
        hideLastBtn.style.display = 'none';
    }
}

function showMoreNews(e) {
    if (e) e.preventDefault();
    let shown = 0;
    for (let i = initialShowCount; i < allNews.length && shown < batchSize; i++) {
        if (allNews[i].classList.contains('hidden-news')) {
            allNews[i].classList.remove('hidden-news');
            allNews[i].classList.add('show');
            setTimeout(() => {
                allNews[i].classList.remove('show');
            }, 400);
            shown++;
        }
    }
    updateButtonsState();
}

function hideLastNews(e) {
    if (e) e.preventDefault();
    let hidden = 0;
    for (let i = allNews.length - 1; i >= initialShowCount && hidden < batchSize; i--) {
        if (!allNews[i].classList.contains('hidden-news')) {
            allNews[i].classList.add('hidden-news');
            hidden++;
        }
    }
    updateButtonsState();
    let lastVisible = null;
    for (let i = allNews.length - 1; i >= 0; i--) {
        if (!allNews[i].classList.contains('hidden-news')) {
            lastVisible = allNews[i];
            break;
        }
    }
    if (lastVisible) {
        const pos = lastVisible.getBoundingClientRect().top + window.scrollY;
        window.scrollTo({ top: pos - 100, behavior: 'smooth' });
    }
}

function resetNewsState() {
    allNews.forEach((news, index) => {
        if (index >= initialShowCount) {
            news.classList.add('hidden-news');
        } else {
            news.classList.remove('hidden-news');
        }
    });
    updateButtonsState();
}

if (allNews.length > 0) resetNewsState();
if (loadMoreBtn) loadMoreBtn.addEventListener('click', showMoreNews);
if (hideLastBtn) hideLastBtn.addEventListener('click', hideLastNews);
window.addEventListener('pageshow', () => resetNewsState());
document.addEventListener('visibilitychange', () => !document.hidden && resetNewsState());

// ========== ФУНКЦИЯ ПЕРЕСЧЕТА ВЫСОТЫ БОКОВОЙ ПАНЕЛИ (БЕЗ ДЕРГАНИЙ) ==========
function forceSidebarUpdate() {
    const sidebar = document.querySelector('.sidebar-sticky-wrapper');
    if (sidebar) {
        // Просто обновляем скролл без сброса max-height
        sidebar.style.overflow = 'auto';
        setTimeout(() => {
            sidebar.style.overflow = '';
        }, 1);
    }
}

// ========== ФИКС: ПЛАВНОЕ ОБНОВЛЕНИЕ ВЫСОТЫ АККОРДЕОНА ==========
function forceTagsAccordionUpdate() {
    const tagsItem = document.querySelector('.filter-accordion:has(.tag-filters-container)');
    if (!tagsItem) return;
    
    const content = tagsItem.querySelector('.filter-content');
    if (!content || !content.classList.contains('show')) return;
    
    // Просто обновляем max-height на новое значение
    const newHeight = content.scrollHeight;
    content.style.maxHeight = newHeight + 'px';
    forceSidebarUpdate();
}

// ========== КАСТОМНЫЙ АККОРДЕОН ДЛЯ ФИЛЬТРОВ ==========
function initFilterAccordion() {
    const accordionButtons = document.querySelectorAll('#filterAccordion .filter-toggle-btn');
    
    accordionButtons.forEach((button) => {
        const parent = button.closest('.accordion-item');
        const collapse = parent ? parent.querySelector('.filter-content') : null;
        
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
                        const otherCollapse = otherParent ? otherParent.querySelector('.filter-content') : null;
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
            setTimeout(forceSidebarUpdate, 50);
        });
    });
}

// ========== ОТОБРАЖЕНИЕ ВЫБРАННЫХ ТЕГОВ ==========
function updateSelectedTagsDisplay(selectedTagsDisplay, currentTags, tagFilters) {
    if (!selectedTagsDisplay) return;
    selectedTagsDisplay.innerHTML = '';
    currentTags.forEach((tagSlug, index) => {
        const tagElement = document.querySelector(`[data-tag="${tagSlug}"]`);
        if (tagElement) {
            const tagName = tagElement.getAttribute('data-tag-name');
            const tagBadge = document.createElement('div');
            tagBadge.className = 'selected-tag';
            tagBadge.innerHTML = `
                ${tagName}
                <span class="remove-tag" data-index="${index}">×</span>
            `;
            selectedTagsDisplay.appendChild(tagBadge);
        }
    });
    
    // Обновляем высоту аккордеона
    forceTagsAccordionUpdate();
}

// ========== ОБНОВЛЕНИЕ СОСТОЯНИЯ ТЕГОВ ==========
function updateTagStates(tagFilters, currentTags) {
    tagFilters.forEach(tag => {
        const tagSlug = tag.getAttribute('data-tag');
        if (currentTags.includes(tagSlug)) {
            tag.classList.add('active');
        } else {
            tag.classList.remove('active');
        }
    });
}

// ========== ПРОВЕРКА НАЛИЧИЯ АКТИВНЫХ ФИЛЬТРОВ ==========
function hasActiveFilters(currentTags) {
    const searchValue = document.querySelector('input[name="search"]').value.trim();
    const categorySelected = document.querySelector('input[name="category"]:not([value=""]):checked') !== null;
    const periodSelected = document.querySelector('input[name="period"]:not([value=""]):checked') !== null;
    const sortValue = document.querySelector('input[name="sort"]:checked')?.value;
    const hasSort = sortValue !== undefined && sortValue !== null;
    return searchValue !== '' || categorySelected || currentTags.length > 0 || periodSelected || hasSort;
}

// ========== СБРОС ВСЕХ ФИЛЬТРОВ ==========
function resetAllFilters(currentTags, tagFilters, selectedTagsDisplay, selectedTagsInput, pageInput) {
    currentTags.length = 0;
    updateTagStates(tagFilters, currentTags);
    updateSelectedTagsDisplay(selectedTagsDisplay, currentTags, tagFilters);
    
    document.querySelector('input[name="category"][value=""]').checked = true;
    document.querySelectorAll('input[name="category"]').forEach(radio => {
        const parent = radio.closest('.filter-checkbox');
        if (parent) {
            if (radio.checked) parent.classList.add('active');
            else parent.classList.remove('active');
        }
    });
    
    document.querySelector('input[name="period"][value=""]').checked = true;
    document.querySelectorAll('input[name="period"]').forEach(radio => {
        const parent = radio.closest('.filter-radio');
        if (parent) {
            if (radio.checked) parent.classList.add('active');
            else parent.classList.remove('active');
        }
    });
    
    const sortRadios = document.querySelectorAll('input[name="sort"]');
    sortRadios.forEach(radio => {
        radio.checked = false;
        const parent = radio.closest('.filter-radio');
        if (parent) parent.classList.remove('active');
    });
    
    document.querySelector('input[name="search"]').value = '';
    document.querySelectorAll('.filter-checkbox:not(:has(input:checked)), .filter-radio:not(:has(input:checked))').forEach(el => {
        el.classList.remove('active');
    });
    
    const filterItems = document.querySelectorAll('#filterAccordion .accordion-item');
    filterItems.forEach((item) => {
        const button = item.querySelector('.filter-toggle-btn');
        const content = item.querySelector('.filter-content');
        if (content && content.classList.contains('show')) {
            content.style.maxHeight = '0';
            content.classList.remove('show');
            button.classList.add('collapsed');
        }
    });
    
    selectedTagsInput.value = '';
    pageInput.value = 1;
    setTimeout(forceSidebarUpdate, 100);
}







// ========== УДАЛЕНИЕ ОТДЕЛЬНОГО ФИЛЬТРА ==========
function removeFilter(filterType, filterValue, currentTags, tagFilters, selectedTagsDisplay, selectedTagsInput, pageInput, filterForm) {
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
    else if (filterType === 'tag') {
        const index = currentTags.indexOf(filterValue);
        if (index !== -1) {
            currentTags.splice(index, 1);
            updateTagStates(tagFilters, currentTags);
            updateSelectedTagsDisplay(selectedTagsDisplay, currentTags, tagFilters);
        }
    }
    else if (filterType === 'period') {
        document.querySelector('input[name="period"][value=""]').checked = true;
        document.querySelectorAll('input[name="period"]').forEach(radio => {
            const parent = radio.closest('.filter-radio');
            if (parent) {
                if (radio.checked) parent.classList.add('active');
                else parent.classList.remove('active');
            }
        });
    }
    else if (filterType === 'sort') {
        const sortRadios = document.querySelectorAll('input[name="sort"]');
        sortRadios.forEach(radio => {
            radio.checked = false;
            const parent = radio.closest('.filter-radio');
            if (parent) parent.classList.remove('active');
        });
    }
    
    selectedTagsInput.value = currentTags.join(',');
    pageInput.value = 1;
    filterForm.submit();
}

// ========== ОСНОВНАЯ ФУНКЦИЯ ИНИЦИАЛИЗАЦИИ ==========
function initNewsPage() {
    const filterForm = document.getElementById('filter-form');
    if (!filterForm) return;
    
    const selectedTagsInput = document.getElementById('selected-tags');
    const selectedTagsDisplay = document.getElementById('selected-tags-display');
    const pageInput = document.getElementById('page-input');
    const tagFilters = document.querySelectorAll('.tag-filter-item');
    const paginationLinks = document.querySelectorAll('.pagination a[data-page]');
    const resetButton = document.getElementById('reset-filters-btn');
    const applyButton = filterForm.querySelector('button[type="submit"]');
    
    let currentTags = selectedTagsInput.value ? selectedTagsInput.value.split(',').filter(t => t) : [];
    
    setTimeout(() => {
        initFilterAccordion();
    }, 100);
    
    if (selectedTagsDisplay) {
        updateSelectedTagsDisplay(selectedTagsDisplay, currentTags, tagFilters);
    }
    updateTagStates(tagFilters, currentTags);
    
    if (applyButton) {
        applyButton.addEventListener('click', function(e) {
            if (!hasActiveFilters(currentTags)) {
                e.preventDefault();
                return;
            }
        });
    }
    
    tagFilters.forEach(tag => {
        tag.addEventListener('click', function(e) {
            e.preventDefault();
            const tagSlug = this.getAttribute('data-tag');
            
            if (currentTags.includes(tagSlug)) {
                currentTags = currentTags.filter(t => t !== tagSlug);
            } else {
                currentTags.push(tagSlug);
            }
            
            updateTagStates(tagFilters, currentTags);
            if (selectedTagsDisplay) {
                updateSelectedTagsDisplay(selectedTagsDisplay, currentTags, tagFilters);
            }
            if (selectedTagsInput) {
                selectedTagsInput.value = currentTags.join(',');
            }
        });
    });
    
    if (selectedTagsDisplay) {
        selectedTagsDisplay.addEventListener('click', function(e) {
            if (e.target.classList.contains('remove-tag')) {
                const index = parseInt(e.target.getAttribute('data-index'));
                if (!isNaN(index) && index >= 0 && index < currentTags.length) {
                    currentTags.splice(index, 1);
                    updateTagStates(tagFilters, currentTags);
                    updateSelectedTagsDisplay(selectedTagsDisplay, currentTags, tagFilters);
                    if (selectedTagsInput) {
                        selectedTagsInput.value = currentTags.join(',');
                    }
                }
            }
        });
    }
    
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('remove-filter')) {
            e.preventDefault();
            const filterType = e.target.getAttribute('data-filter');
            const filterValue = e.target.getAttribute('data-value');
            removeFilter(filterType, filterValue, currentTags, tagFilters, 
                       selectedTagsDisplay, selectedTagsInput, pageInput, filterForm);
        }
    });
    
    paginationLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const page = this.getAttribute('data-page');
            pageInput.value = page;
            if (selectedTagsInput) {
                selectedTagsInput.value = currentTags.join(',');
            }
            filterForm.submit();
        });
    });
    
    if (resetButton) {
        resetButton.addEventListener('click', function(e) {
            e.preventDefault();
            if (!hasActiveFilters(currentTags)) {
                return;
            }
            resetAllFilters(currentTags, tagFilters, selectedTagsDisplay, selectedTagsInput, pageInput);
            filterForm.submit();
        });
    }
    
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
    
    filterForm.addEventListener('submit', function() {
        if (selectedTagsInput) {
            selectedTagsInput.value = currentTags.join(',');
        }
    });
    
    setTimeout(forceSidebarUpdate, 200);
}
document.addEventListener('DOMContentLoaded', initNewsPage);
})();