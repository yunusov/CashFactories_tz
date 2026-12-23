async function loadHoroscope() {
    const btn = document.getElementById('horoscopeBtn');
    const result = document.getElementById('horoscopeResult');
    const loading = document.getElementById('horoscopeLoading');
    const token = document.querySelector('[name=csrfmiddlewaretoken]').value
    const date = getSelectedDate();

    // 1. Блокируем кнопку и показываем спиннер
    btn.disabled = true;
    btn.classList.add('btn-loading');
    btn.innerHTML = '<i class="bi bi-hourglass-split me-2"></i>Генерация...';
    loading.style.display = 'block';
    result.style.display = 'none';
    result.innerHTML = '';

    try {
        const resp = await fetch(window.HOROSCOPE_URLS.horoscopeToday, {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json",
                            "X-CSRFToken": token
                        },
                        body: JSON.stringify({
                            year: date.year,
                            month: date.month + 1,
                            day: date.day
                        })
                    });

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

function getSelectedDate() {
    const now = new Date();
    if (!window.calendarInstance || !window.calendarInstance.SelectedDate)
    {
        return {    
                    year: now.getFullYear(),
                    month: now.getMonth(),
                    day: now.getDate()
                }
    }
    const d = window.calendarInstance.SelectedDate;
    return {
        year: d.year,
        month: d.month,
        day: d.day
    };
}
