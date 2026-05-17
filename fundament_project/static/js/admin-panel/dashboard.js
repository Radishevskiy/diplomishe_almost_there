(function() {
    // Ждем загрузки страницы
    function initCharts() {
        // Проверяем что Chart доступен
        if (typeof Chart === 'undefined') {
            console.error('Chart.js не загружен');
            return;
        }
        
        // Получаем данные из контекста Django
        let chartData = {{ chart_data|safe|default:'[]' }};
        
        // Если данные пустые или нет - создаем заглушку
        if (!chartData || chartData.length === 0) {
            chartData = [];
            const today = new Date();
            for (let i = 6; i >= 0; i--) {
                const date = new Date(today);
                date.setDate(today.getDate() - i);
                chartData.push({
                    date: date.getDate() + '.' + (date.getMonth() + 1),
                    articles: 0,
                    products: 0,
                    orders: 0
                });
            }
        }
        
        const labels = chartData.map(function(item) { return item.date; });
        
        // График статей
        const articlesCanvas = document.getElementById('articlesChart');
        if (articlesCanvas) {
            new Chart(articlesCanvas, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Новые статьи',
                        data: chartData.map(function(item) { return item.articles; }),
                        borderColor: '#60a5fa',
                        backgroundColor: 'rgba(96, 165, 250, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: { labels: { color: '#e5e7eb' } }
                    }
                }
            });
        }
        
        // График товаров
        const productsCanvas = document.getElementById('productsChart');
        if (productsCanvas) {
            new Chart(productsCanvas, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Новые товары',
                        data: chartData.map(function(item) { return item.products; }),
                        borderColor: '#4ade80',
                        backgroundColor: 'rgba(74, 222, 128, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: { labels: { color: '#e5e7eb' } }
                    }
                }
            });
        }
        
        // График заказов
        const ordersCanvas = document.getElementById('ordersChart');
        if (ordersCanvas) {
            new Chart(ordersCanvas, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Новые заказы',
                        data: chartData.map(function(item) { return item.orders; }),
                        borderColor: '#fbbf24',
                        backgroundColor: 'rgba(251, 191, 36, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: { labels: { color: '#e5e7eb' } }
                    }
                }
            });
        }
    }
    
    // Запускаем когда DOM загружен
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initCharts);
    } else {
        initCharts();
    }
})();