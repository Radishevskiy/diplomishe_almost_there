// contacts.js

// Функция для показа всплывающего уведомления
function showToast(message, type = 'success') {
    const oldToasts = document.querySelectorAll('.toast-notification');
    oldToasts.forEach(toast => toast.remove());
    
    const toast = document.createElement('div');
    toast.className = `toast-notification ${type}`;
    
    let icon = '';
    let title = '';
    if (type === 'success') {
        icon = 'bi-check-circle-fill';
        title = 'Успешно!';
    } else if (type === 'error') {
        icon = 'bi-x-circle-fill';
        title = 'Ошибка!';
    } else {
        icon = 'bi-info-circle-fill';
        title = 'Внимание!';
    }
    
    toast.innerHTML = `
        <div class="toast-header">
            <i class="bi ${icon}"></i>
            <strong>${title}</strong>
            <button class="close-toast" onclick="this.closest('.toast-notification').remove();">×</button>
        </div>
        <div class="toast-body">
            ${message}
        </div>
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        if (toast && toast.parentNode) {
            toast.style.animation = 'fadeOut 0.3s ease';
            setTimeout(() => {
                if (toast && toast.parentNode) toast.remove();
            }, 300);
        }
    }, 5000);
}

// Перехватываем сообщения Django и показываем через toast
const messagesContainer = document.querySelector('#django-messages');
if (messagesContainer) {
    const messages = messagesContainer.querySelectorAll('.alert');
    messages.forEach(msg => {
        const text = msg.innerText.trim();
        if (text) {
            let type = 'success';
            if (msg.classList.contains('alert-danger')) type = 'error';
            else if (msg.classList.contains('alert-warning')) type = 'warning';
            showToast(text, type);
        }
    });
}

document.addEventListener('DOMContentLoaded', function() {
    // Получаем данные из глобальной переменной
    const preSelected = window.contactsData && window.contactsData.preSelectedProduct ? window.contactsData.preSelectedProduct : null;
    
    // ========== МАСКА ТЕЛЕФОНА ==========
    const phoneInput = document.getElementById('phone');
    if (phoneInput && typeof IMask !== 'undefined') {
        IMask(phoneInput, {
            mask: '+{7} (000) 000-00-00',
            lazy: false,
            placeholderChar: '_'
        });
    }
    
    const subjectSelect = document.getElementById('subject_type');
    const customSubjectGroup = document.getElementById('custom-subject-group');
    const customSubjectInput = document.getElementById('custom_subject');
    const orderFields = document.getElementById('order-fields');
    const messageField = document.getElementById('message-field');
    const formTitle = document.getElementById('formTitle');
    const submitBtnText = document.getElementById('submitBtnText');
    const formHeader = document.getElementById('formHeader');
    
    const productIdInput = document.getElementById('product_id');
    const productStockInput = document.getElementById('product_stock');
    const productThumb = document.getElementById('product_thumbnail');
    const productNameDisplay = document.getElementById('selected_product_name_display');
    const quantityInput = document.getElementById('quantity');
    const stockQuantityDisplay = document.getElementById('stock_quantity');
    const deliveryPickup = document.getElementById('delivery_pickup');
    const deliveryDelivery = document.getElementById('delivery_delivery');
    const pickupPointsBlock = document.getElementById('pickup_points_block');
    const deliveryAddressBlock = document.getElementById('delivery_address_block');
    const deliveryAddress = document.getElementById('delivery_address');
    const orderInfoMessage = document.getElementById('order-info-message');
    const quantityWarning = document.getElementById('quantity-warning');
    
    const unitPriceInput = document.getElementById('unit_price');
    const totalPriceInput = document.getElementById('total_price');
    
    function calculateTotalPrice() {
        const unitPrice = parseFloat(unitPriceInput.value) || 0;
        const quantity = parseInt(quantityInput.value) || 0;
        const totalPrice = unitPrice * quantity;
        totalPriceInput.value = totalPrice.toFixed(2);
    }
    
    function updateStockStatus() {
        if (!productIdInput.value) {
            quantityWarning.style.display = 'none';
            orderInfoMessage.className = 'order-info-message';
            orderInfoMessage.innerHTML = '<i class="bi bi-info-circle"></i> <span id="order-info-text">Выберите товар для оформления заказа.</span>';
            return;
        }
        
        const stock = parseInt(productStockInput.value) || 0;
        const quantity = parseInt(quantityInput.value) || 1;
        
        if (quantity < 1) {
            quantityWarning.style.display = 'block';
            quantityWarning.className = 'stock-status warning';
            quantityWarning.innerHTML = '<i class="bi bi-exclamation-triangle"></i> Количество должно быть не менее 1';
            orderInfoMessage.className = 'order-info-message warning';
            orderInfoMessage.innerHTML = '<i class="bi bi-exclamation-triangle"></i> <span id="order-info-text">Количество товара должно быть не менее 1.</span>';
            return;
        }
        
        if (stock <= 0) {
            quantityWarning.style.display = 'block';
            quantityWarning.className = 'stock-status out-of-stock';
            quantityWarning.innerHTML = '<i class="bi bi-x-circle"></i> Товара нет в наличии';
            orderInfoMessage.className = 'order-info-message warning';
            orderInfoMessage.innerHTML = '<i class="bi bi-exclamation-triangle"></i> <span id="order-info-text">Товара нет в наличии. Оставьте заявку, и как только необходимое количество товара появится на складе, мы свяжемся с вами.</span>';
        } else if (quantity > stock) {
            quantityWarning.style.display = 'block';
            quantityWarning.className = 'stock-status warning';
            quantityWarning.innerHTML = '<i class="bi bi-exclamation-triangle"></i> Недостаточно товара на складе';
            orderInfoMessage.className = 'order-info-message warning';
            orderInfoMessage.innerHTML = '<i class="bi bi-exclamation-triangle"></i> <span id="order-info-text">Недостаточное количество товара на складе. Вы можете оформить заявку, и как только необходимое количество появится, мы свяжемся с вами.</span>';
        } else {
            quantityWarning.style.display = 'none';
            orderInfoMessage.className = 'order-info-message success';
            orderInfoMessage.innerHTML = '<i class="bi bi-check-circle"></i> <span id="order-info-text">Товар в наличии. Наш менеджер свяжется с вами для уточнения сроков доставки и способа оплаты.</span>';
        }
        
        calculateTotalPrice();
    }
    
    function updateProductDisplay(product) {
        if (product) {
            productIdInput.value = product.id;
            productStockInput.value = product.stock;
            productNameDisplay.value = product.name;
            stockQuantityDisplay.value = product.stock + ' шт.';
            
            const productSlugInput = document.getElementById('product_slug');
            if (productSlugInput && product.slug) {
                productSlugInput.value = product.slug;
            }
            
            const price = product.price || 0;
            unitPriceInput.value = price;
            calculateTotalPrice();
            
            if (product.main_image && product.main_image !== '') {
                productThumb.src = product.main_image;
            } else {
                productThumb.src = '/static/images/no-image.jpg';
            }
            updateStockStatus();
        }
    }
    
    if (productThumb) {
        productThumb.style.cursor = 'pointer';
        productThumb.addEventListener('click', function() {
            const productSlug = document.getElementById('product_slug') ? document.getElementById('product_slug').value : '';
            if (productSlug) {
                window.location.href = `/catalog/product/${productSlug}/`;
            } else {
                window.location.href = '/catalog/';
            }
        });
    }
    
    function animateHeader() {
        formHeader.classList.add('animate');
        setTimeout(() => {
            formHeader.classList.remove('animate');
        }, 300);
    }
    
    function toggleDeliveryMethod() {
        const deliveryNotice = document.getElementById('delivery-notice');
        
        if (deliveryPickup && deliveryPickup.checked) {
            if (pickupPointsBlock) pickupPointsBlock.style.display = 'block';
            if (deliveryAddressBlock) deliveryAddressBlock.style.display = 'none';
            if (deliveryAddress) deliveryAddress.required = false;
            document.querySelectorAll('input[name="pickup_point"]').forEach(radio => {
                radio.required = true;
            });
            if (deliveryNotice) deliveryNotice.classList.remove('show');
        } else if (deliveryDelivery && deliveryDelivery.checked) {
            if (pickupPointsBlock) pickupPointsBlock.style.display = 'none';
            if (deliveryAddressBlock) deliveryAddressBlock.style.display = 'block';
            if (deliveryAddress) deliveryAddress.required = true;
            document.querySelectorAll('input[name="pickup_point"]').forEach(radio => {
                radio.required = false;
            });
            if (deliveryNotice) {
                setTimeout(() => {
                    deliveryNotice.classList.add('show');
                }, 50);
            }
        }
    }
    
    function toggleOrderFields() {
        if (subjectSelect.value === 'order') {
            const isAlreadyOrder = formTitle.textContent === 'Форма заказа товара';
            
            if (orderFields) orderFields.style.display = 'block';
            if (messageField) messageField.style.display = 'none';
            
            if (customSubjectGroup && customSubjectGroup.classList.contains('show')) {
                customSubjectGroup.classList.remove('show');
                setTimeout(() => {
                    if (customSubjectGroup) customSubjectGroup.style.display = 'none';
                }, 300);
            } else if (customSubjectGroup) {
                customSubjectGroup.style.display = 'none';
            }
            if (customSubjectInput) customSubjectInput.required = false;
            
            if (!isAlreadyOrder) {
                formTitle.textContent = 'Форма заказа товара';
                submitBtnText.textContent = 'Оформить заказ';
                animateHeader();
            }
            
            if (!productIdInput.value) {
                orderInfoMessage.className = 'order-info-message';
                orderInfoMessage.innerHTML = '<i class="bi bi-info-circle"></i> <span id="order-info-text">Выберите товар для оформления заказа.</span>';
                if (quantityWarning) quantityWarning.style.display = 'none';
            }
            
            const messageFieldElem = document.getElementById('message-field');
            if (messageFieldElem) {
                messageFieldElem.querySelector('#message').required = false;
            }
            if (productIdInput) productIdInput.required = true;
            if (quantityInput) quantityInput.required = true;
            
            toggleDeliveryMethod();
            updateStockStatus();
        } else {
            const isAlreadyFeedback = formTitle.textContent === 'Форма обратной связи';
            
            if (orderFields) orderFields.style.display = 'none';
            if (messageField) messageField.style.display = 'block';
            
            if (!isAlreadyFeedback) {
                formTitle.textContent = 'Форма обратной связи';
                submitBtnText.textContent = 'Отправить сообщение';
                animateHeader();
            }
            
            const messageFieldElem = document.getElementById('message-field');
            if (messageFieldElem) {
                messageFieldElem.querySelector('#message').required = true;
            }
            if (productIdInput) productIdInput.required = false;
            if (quantityInput) quantityInput.required = false;
            
            if (subjectSelect.value === 'other') {
                if (customSubjectGroup) {
                    customSubjectGroup.style.display = 'block';
                    setTimeout(() => {
                        if (customSubjectGroup) customSubjectGroup.classList.add('show');
                    }, 10);
                }
                if (customSubjectInput) customSubjectInput.required = true;
            } else {
                if (customSubjectGroup && customSubjectGroup.classList.contains('show')) {
                    customSubjectGroup.classList.remove('show');
                    setTimeout(() => {
                        if (customSubjectGroup) customSubjectGroup.style.display = 'none';
                    }, 300);
                } else if (customSubjectGroup) {
                    customSubjectGroup.style.display = 'none';
                }
                if (customSubjectInput) customSubjectInput.required = false;
            }
        }
    }
    
    function highlightEmptyFields() {
        const requiredFields = document.querySelectorAll('[required]');
        let hasError = false;
        
        requiredFields.forEach(field => {
            field.classList.remove('error');
            if (field.tagName === 'SELECT' && field.value === '') {
                field.classList.add('error');
                hasError = true;
            } else if (field.tagName !== 'SELECT' && !field.value.trim()) {
                field.classList.add('error');
                hasError = true;
            }
        });
        
        return hasError;
    }
    
    if (deliveryPickup) deliveryPickup.addEventListener('change', toggleDeliveryMethod);
    if (deliveryDelivery) deliveryDelivery.addEventListener('change', toggleDeliveryMethod);
    if (quantityInput) {
        quantityInput.addEventListener('input', updateStockStatus);
        quantityInput.addEventListener('input', calculateTotalPrice);
    }
    
    // Показываем уведомление при успешной отправке
    (function() {
        const urlParams = new URLSearchParams(window.location.search);
        const success = urlParams.get('success');
        const type = urlParams.get('type');
        
        if (success === '1') {
            const toast = document.createElement('div');
            toast.className = 'toast-notification success';
            
            let message = '';
            if (type === 'order') {
                message = '✅ Заказ успешно оформлен!<br><br>Наш менеджер свяжется с вами в ближайшее время.';
            } else if (type === 'message') {
                message = '✅ Ваше сообщение успешно отправлено!<br><br>Мы свяжемся с вами в ближайшее время.';
            } else {
                message = '✅ Операция выполнена успешно!';
            }
            
            toast.innerHTML = `
                <div class="toast-header">
                    <i class="bi bi-check-circle-fill"></i>
                    <strong>Успешно!</strong>
                    <button class="close-toast" onclick="this.closest('.toast-notification').remove();">×</button>
                </div>
                <div class="toast-body">
                    ${message}
                </div>
            `;
            
            document.body.appendChild(toast);
            
            setTimeout(() => {
                if (toast && toast.parentNode) {
                    toast.style.animation = 'fadeOut 0.3s ease';
                    setTimeout(() => {
                        if (toast && toast.parentNode) toast.remove();
                    }, 300);
                }
            }, 8000);
            
            const newUrl = window.location.pathname;
            window.history.replaceState({}, document.title, newUrl);
        }
    })();
    
    // Инициализация с предвыбранным товаром
    if (preSelected && preSelected.id && preSelected.id !== '') {
        subjectSelect.value = 'order';
        subjectSelect.dispatchEvent(new Event('change'));
        
        updateProductDisplay({
            id: preSelected.id,
            name: preSelected.name,
            stock: parseInt(preSelected.stock) || 0,
            slug: preSelected.slug,
            price: parseFloat(preSelected.price) || 0,
            main_image: preSelected.main_image
        });
    }
    
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            if (highlightEmptyFields()) {
                e.preventDefault();
                const firstError = document.querySelector('.error');
                if (firstError) {
                    firstError.focus();
                }
                return false;
            }
            
            if (subjectSelect.value === 'order') {
                if (!productIdInput.value) {
                    e.preventDefault();
                    alert('Пожалуйста, выберите товар для заказа');
                    return false;
                }
                if (!quantityInput.value || parseInt(quantityInput.value) < 1) {
                    e.preventDefault();
                    alert('Пожалуйста, укажите количество товара (не менее 1)');
                    quantityInput.focus();
                    return false;
                }
                if (deliveryDelivery && deliveryDelivery.checked && deliveryAddress && !deliveryAddress.value.trim()) {
                    e.preventDefault();
                    alert('Пожалуйста, укажите адрес доставки');
                    deliveryAddress.focus();
                    return false;
                }
                if (deliveryPickup && deliveryPickup.checked && !document.querySelector('input[name="pickup_point"]:checked')) {
                    e.preventDefault();
                    alert('Пожалуйста, выберите пункт самовывоза');
                    return false;
                }
            } else if (subjectSelect.value === 'other') {
                if (!customSubjectInput.value.trim()) {
                    e.preventDefault();
                    alert('Пожалуйста, укажите свою тему сообщения');
                    customSubjectInput.focus();
                    return false;
                }
            }
            return true;
        });
    }
    
    if (subjectSelect) {
        subjectSelect.addEventListener('change', toggleOrderFields);
        toggleOrderFields();
    }
    toggleDeliveryMethod();
});

// ========== КАРТА ==========
let map;
let placemarks = [];

function initMap() {
    const shops = [
        {
            name: 'Магазин "Фундамент" на Почтовой',
            address: 'г. Курск, Почтовая улица, 17',
            coords: [51.733446, 36.187823],
            phone: '+7 (4712) 12-34-56',
            hours: 'Пн-Пт: 9:00-19:00, Сб: 10:00-17:00'
        },
        {
            name: 'Магазин "Фундамент" на Пучковке',
            address: 'г. Курск, улица Пучковка, 17А',
            coords: [51.757987, 36.151136],
            phone: '+7 (4712) 23-45-67',
            hours: 'Пн-Пт: 9:00-20:00, Сб: 10:00-18:00'
        },
        {
            name: 'Магазин "Фундамент" на Магистральном',
            address: 'г. Курск, Магистральный проезд, 17',
            coords: [51.647968, 36.147803],
            phone: '+7 (4712) 34-56-78',
            hours: 'Пн-Пт: 9:00-18:00, Сб: 10:00-16:00'
        }
    ];
    
    if (typeof ymaps === 'undefined') return;
    
    map = new ymaps.Map('map', {
        center: [51.730000, 36.200000],
        zoom: 13,
        controls: ['zoomControl', 'fullscreenControl', 'typeSelector']
    });
    
    window.map = map;
    
    shops.forEach((shop, index) => {
        const balloonContent = `
            <div style="font-family: inherit; min-width: 250px;">
                <div style="background: #0d6efd; color: white; padding: 10px 35px 10px 15px; font-weight: 700; border-radius: 12px 12px 0 0;">
                    <i class="bi bi-shop" style="margin-right: 8px;"></i> ${shop.name}
                </div>
                <div style="padding: 12px 15px; background: white; border-radius: 0 0 12px 12px;">
                    <div style="margin-bottom: 8px; color: #6c757d; font-size: 13px;">
                        <i class="bi bi-geo-alt" style="color: #0d6efd; margin-right: 8px;"></i> ${shop.address}
                    </div>
                    <div style="margin-bottom: 8px; color: #28a745; font-size: 14px; font-weight: 500;">
                        <i class="bi bi-telephone" style="margin-right: 8px;"></i> ${shop.phone}
                    </div>
                    <div style="color: #6c757d; font-size: 12px; padding-top: 8px; border-top: 1px solid #dee2e6;">
                        <i class="bi bi-clock" style="color: #0d6efd; margin-right: 8px;"></i> ${shop.hours}
                    </div>
                </div>
            </div>
        `;
        
        const placemark = new ymaps.Placemark(shop.coords, {
            hintContent: shop.name,
            balloonContent: balloonContent
        }, {
            preset: 'islands#redCircleIcon',
            iconColor: '#0d6efd',
            openBalloonOnClick: true,
            balloonOffset: [0, -30]
        });
        
        map.geoObjects.add(placemark);
        placemarks.push(placemark);
    });
    
    window.placemarks = placemarks;
    map.behaviors.enable('scrollZoom');
    
    const addressItems = document.querySelectorAll('.address-item');
    
    addressItems.forEach((item, index) => {
        item.addEventListener('click', function() {
            addressItems.forEach(el => el.classList.remove('active'));
            this.classList.add('active');
            
            const shopCoords = shops[index].coords;
            map.panTo(shopCoords, { flying: true, duration: 500 });
            if (map.getZoom() < 15) map.setZoom(15, { duration: 500 });
            
            setTimeout(() => {
                if (placemarks[index]) placemarks[index].balloon.open();
            }, 550);
        });
    });
    
    document.querySelectorAll('.scroll-to-map').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const shopIndex = parseInt(this.getAttribute('data-shop-index'));
            if (addressItems[shopIndex]) addressItems[shopIndex].click();
        });
    });
    
    window.addEventListener('resize', function() {
        if (map && map.container) {
            map.container.fitToViewport();
        }
    });
}

if (typeof ymaps !== 'undefined') {
    ymaps.ready(initMap);
}

function initMap() {
    const shops = [
        {
            name: 'Магазин "Фундамент" на Почтовой',
            address: 'г. Курск, Почтовая улица, 17',
            coords: [51.733446, 36.187823],
            phone: '+7 (4712) 12-34-56',
            hours: 'Пн-Пт: 9:00-19:00, Сб: 10:00-17:00'
        },
        {
            name: 'Магазин "Фундамент" на Пучковке',
            address: 'г. Курск, улица Пучковка, 17А',
            coords: [51.757987, 36.151136],
            phone: '+7 (4712) 23-45-67',
            hours: 'Пн-Пт: 9:00-20:00, Сб: 10:00-18:00'
        },
        {
            name: 'Магазин "Фундамент" на Магистральном',
            address: 'г. Курск, Магистральный проезд, 17',
            coords: [51.647968, 36.147803],
            phone: '+7 (4712) 34-56-78',
            hours: 'Пн-Пт: 9:00-18:00, Сб: 10:00-16:00'
        }
    ];
    
    map = new ymaps.Map('map', {
        center: [51.730000, 36.200000],
        zoom: 13,
        controls: ['zoomControl', 'fullscreenControl', 'typeSelector']
    });
    
    window.map = map;
    
    shops.forEach((shop, index) => {
        const balloonContent = `
            <div style="font-family: inherit; min-width: 250px;">
                <div style="background: #0d6efd; color: white; padding: 10px 35px 10px 15px; font-weight: 700; border-radius: 12px 12px 0 0;">
                    <i class="bi bi-shop" style="margin-right: 8px;"></i> ${shop.name}
                </div>
                <div style="padding: 12px 15px; background: white; border-radius: 0 0 12px 12px;">
                    <div style="margin-bottom: 8px; color: #6c757d; font-size: 13px;">
                        <i class="bi bi-geo-alt" style="color: #0d6efd; margin-right: 8px;"></i> ${shop.address}
                    </div>
                    <div style="margin-bottom: 8px; color: #28a745; font-size: 14px; font-weight: 500;">
                        <i class="bi bi-telephone" style="margin-right: 8px;"></i> ${shop.phone}
                    </div>
                    <div style="color: #6c757d; font-size: 12px; padding-top: 8px; border-top: 1px solid #dee2e6;">
                        <i class="bi bi-clock" style="color: #0d6efd; margin-right: 8px;"></i> ${shop.hours}
                    </div>
                </div>
            </div>
        `;
        
        const placemark = new ymaps.Placemark(shop.coords, {
            hintContent: shop.name,
            balloonContent: balloonContent
        }, {
            preset: 'islands#redCircleIcon',
            iconColor: '#0d6efd',
            openBalloonOnClick: true,
            balloonOffset: [0, -30]
        });
        
        map.geoObjects.add(placemark);
        placemarks.push(placemark);
    });
    
    window.placemarks = placemarks;
    map.behaviors.enable('scrollZoom');
    
    const addressItems = document.querySelectorAll('.address-item');
    
    addressItems.forEach((item, index) => {
        item.addEventListener('click', function() {
            addressItems.forEach(el => el.classList.remove('active'));
            this.classList.add('active');
            
            const shopCoords = shops[index].coords;
            map.panTo(shopCoords, { flying: true, duration: 500 });
            if (map.getZoom() < 15) map.setZoom(15, { duration: 500 });
            
            setTimeout(() => {
                if (placemarks[index]) placemarks[index].balloon.open();
            }, 550);
        });
    });
    
    document.querySelectorAll('.scroll-to-map').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const shopIndex = parseInt(this.getAttribute('data-shop-index'));
            addressItems[shopIndex].click();
        });
    });
    
    window.addEventListener('resize', function() {
        map.container.fitToViewport();
    });
}