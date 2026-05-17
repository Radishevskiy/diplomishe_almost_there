// --- Логика переключения изображений ---
const mainImage = document.getElementById('mainImage');
const thumbnails = document.querySelectorAll('.thumbnail-img.real');
let originalMainSrc = mainImage.src;

const originalThumbSrcs = [];
thumbnails.forEach((thumb, idx) => {
    originalThumbSrcs[idx] = thumb.getAttribute('data-original-src') || thumb.src;
});

function resetActiveThumbnails() {
    thumbnails.forEach(thumb => {
        thumb.classList.remove('active');
    });
}

function swapImages(newMainSrc, oldMainSrc, clickedThumb) {
    clickedThumb.src = oldMainSrc;
    clickedThumb.setAttribute('data-full-src', oldMainSrc);
    resetActiveThumbnails();
    clickedThumb.classList.add('active');
}

function thumbClickHandler(e) {
    const thumb = e.currentTarget;
    const newMainSrc = thumb.getAttribute('data-full-src') || thumb.src;
    const oldMainSrc = mainImage.src;
    if (newMainSrc === oldMainSrc) return;
    mainImage.src = newMainSrc;
    swapImages(newMainSrc, oldMainSrc, thumb);
}

thumbnails.forEach(thumb => {
    thumb.removeEventListener('click', thumbClickHandler);
    thumb.addEventListener('click', thumbClickHandler);
});

function resetAllImages() {
    mainImage.src = originalMainSrc;
    thumbnails.forEach((thumb, idx) => {
        const originalSrc = originalThumbSrcs[idx];
        thumb.src = originalSrc;
        thumb.setAttribute('data-full-src', originalSrc);
    });
    resetActiveThumbnails();
}

// Двойной клик по контейнеру с изображением возвращает всё в исходное состояние
const imageContainer = document.querySelector('.product-image-container');
if (imageContainer) {
    imageContainer.addEventListener('dblclick', function(e) {
        // Не срабатывает если клик по бейджу или по подсказке
        if (e.target.classList && e.target.classList.contains('badge')) return;
        if (e.target.id === 'imageHint') return;
        if (e.target.closest('.image-hint')) return;
        resetAllImages();
    });
}

// Обработчик клика по подсказке (показывает сообщение, не трогает изображение)
const hintElement = document.getElementById('imageHint');
if (hintElement) {
    hintElement.addEventListener('click', function(e) {
        e.stopPropagation();
        
        // Удаляем существующее уведомление, если есть
        const existingToast = document.querySelector('.hint-toast');
        if (existingToast) existingToast.remove();
        
        // Создаем новое уведомление
        const toast = document.createElement('div');
        toast.className = 'hint-toast';
        toast.innerHTML = '<i class="bi bi-info-circle-fill me-2"></i> Двойной клик по фото - возврат основного изображения';
        document.body.appendChild(toast);
        
        // Показываем уведомление
        setTimeout(() => toast.classList.add('show'), 10);
        
        // Скрываем и удаляем через 3 секунды
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    });
}

function shareProduct() {
    if (navigator.share) {
        navigator.share({
            title: '{{ product.name|escapejs }}',
            text: 'Посмотрите этот строительный материал: {{ product.name|escapejs }}',
            url: window.location.href,
        }).catch((error) => console.log('Ошибка:', error));
    } else {
        navigator.clipboard.writeText(window.location.href).then(() => {
            alert('Ссылка скопирована в буфер обмена!');
        });
    }
}