// Sidebar Toggle
document.addEventListener('DOMContentLoaded', function() {
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebar = document.querySelector('.admin-sidebar');
    
    if (sidebarToggle) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('open');
        });
    }
    
    // Закрытие сайдбара при клике вне его на мобилках
    document.addEventListener('click', function(event) {
        if (window.innerWidth <= 768 && sidebar && sidebar.classList.contains('open')) {
            if (!sidebar.contains(event.target) && !sidebarToggle.contains(event.target)) {
                sidebar.classList.remove('open');
            }
        }
    });
    
    // Auto-close alerts
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        const closeBtn = alert.querySelector('.alert-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', function() {
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 300);
            });
        }
        
        // Auto close after 5 seconds
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => {
                if (alert.parentNode) alert.remove();
            }, 300);
        }, 5000);
    });
    
    // Characteristic management
    const addCharBtn = document.getElementById('addCharBtn');
    const charsContainer = document.getElementById('characteristicsContainer');
    
    if (addCharBtn && charsContainer) {
        addCharBtn.addEventListener('click', function() {
            const charCount = charsContainer.children.length;
            const newChar = document.createElement('div');
            newChar.className = 'char-item';
            newChar.innerHTML = `
                <input type="text" name="char_key_${charCount}" placeholder="Название характеристики" class="char-key">
                <input type="text" name="char_value_${charCount}" placeholder="Значение" class="char-value">
                <button type="button" class="remove-char"><i class="fas fa-times"></i></button>
            `;
            charsContainer.appendChild(newChar);
            
            // Add remove handler
            newChar.querySelector('.remove-char').addEventListener('click', function() {
                newChar.remove();
                // Rename remaining inputs
                document.querySelectorAll('.char-item').forEach((item, idx) => {
                    item.querySelector('.char-key').name = `char_key_${idx}`;
                    item.querySelector('.char-value').name = `char_value_${idx}`;
                });
            });
        });
        
        // Add remove handlers to existing
        document.querySelectorAll('.remove-char').forEach(btn => {
            btn.addEventListener('click', function() {
                btn.closest('.char-item').remove();
            });
        });
    }
    
    // Preview image before upload
    const imageInputs = document.querySelectorAll('input[type="file"][accept*="image"]');
    imageInputs.forEach(input => {
        input.addEventListener('change', function(e) {
            const previewId = this.id + '_preview';
            let preview = document.getElementById(previewId);
            
            if (!preview) {
                preview = document.createElement('div');
                preview.id = previewId;
                preview.style.marginTop = '10px';
                this.parentNode.appendChild(preview);
            }
            
            preview.innerHTML = '';
            
            if (this.files && this.files[0]) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    const img = document.createElement('img');
                    img.src = e.target.result;
                    img.style.maxWidth = '150px';
                    img.style.maxHeight = '150px';
                    img.style.borderRadius = '8px';
                    img.style.border = '1px solid var(--border-color)';
                    preview.appendChild(img);
                };
                reader.readAsDataURL(this.files[0]);
            }
        });
    });
    
    // Confirmation for delete actions
    const deleteForms = document.querySelectorAll('.delete-form');
    deleteForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!confirm('Вы уверены, что хотите удалить эту запись? Это действие нельзя отменить.')) {
                e.preventDefault();
            }
        });
    });
    
    // Slug auto-generation
    const titleInput = document.querySelector('input[name="title"], input[name="name"]');
    const slugInput = document.querySelector('input[name="slug"]');
    
    if (titleInput && slugInput) {
        titleInput.addEventListener('blur', function() {
            if (!slugInput.value || slugInput.value === '') {
                let slug = this.value
                    .toLowerCase()
                    .replace(/[^a-zа-яё0-9\s]/gi, '')
                    .replace(/\s+/g, '-')
                    .replace(/[^a-z0-9-]/gi, '');
                slugInput.value = slug;
            }
        });
    }
});