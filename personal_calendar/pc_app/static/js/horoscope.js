async function loadHoroscope() {
    const btn = document.getElementById('horoscopeBtn');
    const result = document.getElementById('horoscopeResult');
    const loading = document.getElementById('horoscopeLoading');

    // 1. Блокируем кнопку и показываем спиннер
    btn.disabled = true;
    btn.classList.add('btn-loading');
    btn.innerHTML = '<i class="bi bi-hourglass-split me-2"></i>Генерация...';
    loading.style.display = 'block';
    result.style.display = 'none';
    result.innerHTML = '';

    try {
        const resp = await fetch(window.HOROSCOPE_URLS.horoscopeToday);

        if (!resp.ok) {
            throw new Error(`Ошибка сервера: ${resp.status}`);
        }
        const data = await resp.json();
        // 3. Показываем результат
        result.innerHTML = `
            <div class="alert alert-info">
                <strong>${data.zodiac_sign || 'Ваш знак'}</strong><br>
                ${data.horoscope || data.text || 'Гороскоп получен'}
            </div>
        `;
        result.style.display = 'block';
    } catch (e) {
        console.error(e);
        result.innerHTML = `
            <div class="alert alert-danger">
                Не удалось загрузить гороскоп. Попробуйте позже.
            </div>
        `;
        result.style.display = 'block';
    } finally {
        // 4. Всегда разблокируем кнопку и скрываем спиннер
        btn.disabled = false;
        btn.classList.remove('btn-loading');
        btn.innerHTML = '<i class="bi bi-stars me-1"></i>Показать гороскоп';
        loading.style.display = 'none';
    }
}
