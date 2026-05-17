document.addEventListener('DOMContentLoaded', function() {
    const tagsContainer = document.getElementById('tags-scroll-container');
    
    if (tagsContainer) {
        let isDown = false;
        let startX;
        let scrollLeft;
        
        function updateScrollableState() {
            if (tagsContainer.scrollWidth > tagsContainer.clientWidth) {
                tagsContainer.classList.add('scrollable');
            } else {
                tagsContainer.classList.remove('scrollable');
            }
        }
        
        updateScrollableState();
        window.addEventListener('resize', updateScrollableState);
        
        // Мышка
        tagsContainer.addEventListener('mousedown', (e) => {
            if (e.target.closest('.btn')) return;
            
            isDown = true;
            tagsContainer.classList.add('dragging');
            startX = e.pageX - tagsContainer.offsetLeft;
            scrollLeft = tagsContainer.scrollLeft;
            e.preventDefault();
        });
        
        tagsContainer.addEventListener('mouseleave', () => {
            isDown = false;
            tagsContainer.classList.remove('dragging');
        });
        
        tagsContainer.addEventListener('mouseup', () => {
            isDown = false;
            tagsContainer.classList.remove('dragging');
        });
        
        tagsContainer.addEventListener('mousemove', (e) => {
            if (!isDown) return;
            e.preventDefault();
            const x = e.pageX - tagsContainer.offsetLeft;
            const walk = (x - startX) * 2;
            tagsContainer.scrollLeft = scrollLeft - walk;
        });
        
        // Тач-устройства
        tagsContainer.addEventListener('touchstart', (e) => {
            isDown = true;
            startX = e.touches[0].pageX - tagsContainer.offsetLeft;
            scrollLeft = tagsContainer.scrollLeft;
        }, { passive: false });
        
        tagsContainer.addEventListener('touchend', () => {
            isDown = false;
            tagsContainer.classList.remove('dragging');
        });
        
        tagsContainer.addEventListener('touchmove', (e) => {
            if (!isDown) return;
            e.preventDefault();
            const x = e.touches[0].pageX - tagsContainer.offsetLeft;
            const walk = (x - startX) * 2;
            tagsContainer.scrollLeft = scrollLeft - walk;
        }, { passive: false });
        
        tagsContainer.addEventListener('wheel', (e) => {
            if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) {
                tagsContainer.scrollLeft += e.deltaX;
                e.preventDefault();
            }
        }, { passive: false });
        
        tagsContainer.addEventListener('transitionend', () => {
            tagsContainer.style.scrollBehavior = 'smooth';
        });
    }
});