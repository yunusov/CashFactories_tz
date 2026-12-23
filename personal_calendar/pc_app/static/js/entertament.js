const tarotBtn = document.getElementById('tarotBtn');
const tarotBtnHtml = tarotBtn.innerHTML
const tarotResult = document.getElementById('tarotResult');
let tarotReady = true;
tarotBtn.addEventListener('click', async () => {
    if (!tarotReady) return;
    tarotReady = false;
    tarotBtn.disabled = true;
    tarotBtn.innerHTML = '<i class="bi bi-hourglass-split me-2"></i>Выбор карты...';
    try {
        const resp = await fetch(window.ENT_URLS.tarotDraw);
        const data = await resp.json();

        if (data.error) {
            // Ошибка или информационное сообщение с сервера
            tarotResult.innerHTML = `<div class="alert alert-warning">${data.error}</div>`;
            tarotResult.className = 'result-box mt-2 alert alert-warning';
        } else if (data.repeat) {
            // Карта уже вытягивалась сегодня — показываем ту же карту с пометкой
            tarotResult.innerHTML = '';
            const icon = document.createElement('i');
            icon.className = 'bi bi-cards me-2';
            const img = document.createElement('img');
            img.id = 'cardImg'
            img.src = window.ENT_STATIC_URLS.cardImg;
            img.className = 'dice-img';
            img.alt = `Карта ${data.card.name}`;
            const spanName = document.createElement('span');
            spanName.className='tarot-card-name'
            spanName.textContent =data.card.name;
            const spanMean = document.createElement('span');
            spanMean.className='tarot-meaning'
            spanMean.textContent =data.card.meaning;
            const spanArcn = document.createElement('span');
            spanArcn.className='tarot-arcana'
            spanArcn.textContent =data.card.arcana;
            const muted = document.createElement('small');
            muted.className='text-muted';
            muted.innerText='Карта уже выбиралась сегодня! Приходите за новой завтра.';
            tarotResult.className = 'result-box mt-2 alert alert-warning tarot-result';
            
            tarotResult.append(icon, img, spanName, spanMean, spanArcn, muted);
        } else {
            // Новая карта
            tarotResult.innerHTML = '';
            const icon = document.createElement('i');
            icon.className = 'bi bi-cards me-2';
            const img = document.createElement('img');
            img.id = 'cardImg'
            img.src = window.ENT_STATIC_URLS.cardImg;
            img.className = 'dice-img';
            img.alt = `Карта ${data.card.name}`;
            const spanName = document.createElement('span');
            spanName.className = 'tarot-card-name';
            spanName.textContent =data.card.name;
            const spanMean = document.createElement('span');
            spanMean.className='tarot-meaning'
            spanMean.textContent =data.card.meaning;
            const spanArcn = document.createElement('span');
            spanArcn.className='tarot-arcana'
            spanArcn.textContent =data.card.arcana;
            tarotResult.append(icon, img, spanName, spanMean, spanArcn);
        }
        tarotResult.style.display = 'block';
    } catch (e) {
        tarotResult.innerHTML = `<div class="alert alert-danger">Ошибка загрузки карты</div>`;
        tarotResult.className = 'result-box mt-2 alert alert-danger';
        tarotResult.style.display = 'block';
    }
    setTimeout(() => {
        tarotReady = true;
        tarotBtn.disabled = false;
        tarotBtn.innerHTML = tarotBtnHtml;
    }, 10000);
});

const diceBtn = document.getElementById('diceBtn');
const diceBtnHtml = diceBtn.innerHTML
const diceResult = document.getElementById('diceResult');
let diceReady = true;
diceBtn.addEventListener('click', async () => {
    if (!diceReady) return;
    diceReady = false;
    diceBtn.disabled = true;
    diceBtn.innerHTML = '<i class="bi bi-hourglass-split me-2"></i>Бросание...';
    try {
        const resp = await fetch(window.ENT_URLS.diceRoll);
        const data = await resp.json();
        diceResult.innerHTML = '';
        const icon = document.createElement('i');
        icon.className = 'bi bi-dice me-2';
        const strong = document.createElement('strong');
        strong.textContent = data.value + " - ";
        const img = document.createElement('img');
        img.src = data.image_url;
        img.alt = `Кубик ${data.value}`;
        img.className = 'dice-img';

        diceResult.append(icon, document.createTextNode('Выпало: '), strong, img);
        diceResult.style.display = 'block';
    } catch (e) {
        diceResult.innerHTML = 'Ошибка броска';
        diceResult.style.display = 'block';
    }
    setTimeout(() => {
        diceReady = true;
        diceBtn.disabled = false;
        diceBtn.innerHTML = diceBtnHtml;
    }, 10000);
});