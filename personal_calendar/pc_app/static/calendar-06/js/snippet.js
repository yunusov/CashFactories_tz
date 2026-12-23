/*!
 * calendar-06 - Colorlib. Нет jQuery, нет фреймворков.
 * Сценарий страницы, неизменный: никогда не нуждался в jQuery.
 */

/**
 * Конструктор календаря.
 * @param {Object} t - Объект с настройками:
 *   t.RenderID   - Селектор элемента, куда отрисовывать календарь (по умолчанию [data-render="calendar"])
 *   t.DaysOfWeek - Массив названий дней недели (по умолчанию русские сокращения)
 *   t.Months     - Массив названий месяцев (по умолчанию русские)
 *   t.Format     - Формат отображения ("M" или другая строка, берётся первая буква в верхнем регистре)
 */
var Calendar = function(t) {
    // Селектор элемента для отрисовки календаря
    this.divId = t.RenderID ? t.RenderID : '[data-render="calendar"]';
    
    // Названия дней недели (по умолчанию на русском, начинаются с понедельника)
    this.DaysOfWeek = t.DaysOfWeek ? t.DaysOfWeek : ["ПН.", "ВТ.", "СР.", "ЧТ.", "ПТ.", "СБ.", "ВС."];
    
    // Названия месяцев (по умолчанию на русском)
    this.Months = t.Months ? t.Months : ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"];
    
    // Текущая дата для инициализации
    var now = new Date();
    this.CurrentMonth = now.getMonth();      // Текущий месяц (0-11)
    this.CurrentYear = now.getFullYear();    // Текущий год
    
    var format = t.Format;
    // Формат заголовка: берёт первый символ и делает заглавным ("M" по умолчанию)
    this.f = "string" == typeof format ? format.charAt(0).toUpperCase() : "M"
};

/**
 * Переход к следующему месяцу.
 * Если ноябрь (11), переходит к январю следующего года.
 * Иначе инкрементирует месяц.
 */
Calendar.prototype.nextMonth = function() {
    if (this.CurrentMonth === 11) {
        this.CurrentMonth = 0;
        this.CurrentYear = this.CurrentYear + 1;
    } else {
        this.CurrentMonth = this.CurrentMonth + 1;
    }
    this.divId = '[data-active="false"] .render';  // Целевой элемент для отрисовки — неактивная панель
    this.showCurrent()
};

/**
 * Переход к предыдущему месяцу.
 * Если январь (0), переходит к декабрю предыдущего года.
 * Иначе декрементирует месяц.
 */
Calendar.prototype.prevMonth = function() {
    if (this.CurrentMonth === 0) {
        this.CurrentMonth = 11;
        this.CurrentYear = this.CurrentYear - 1;
    } else {
        this.CurrentMonth = this.CurrentMonth - 1;
    }
    this.divId = '[data-active="false"] .render';
    this.showCurrent()
};

/**
 * Переход к предыдущему году.
 */
Calendar.prototype.previousYear = function() {
    this.CurrentYear = this.CurrentYear - 1;
    this.showCurrent()
};

/**
 * Переход к следующему году.
 */
Calendar.prototype.nextYear = function() {
    this.CurrentYear = this.CurrentYear + 1;
    this.showCurrent()
};

/**
 * Отрисовка текущего месяца и года.
 * Вызывает основной метод Calendar() с текущими значениями.
 */
Calendar.prototype.showCurrent = function() {
    this.Calendar(this.CurrentYear, this.CurrentMonth)
};

/**
 * Переключение активной панели месяцев (между month-a и month-b)
 * для анимации смены месяца.
 */
Calendar.prototype.checkActive = function() {
    // Переключаем класс у контейнера месяцев (активен/неактивен)
    var monthsEl = document.querySelector(".months");
    if (monthsEl.getAttribute("class").includes("active")) {
        monthsEl.setAttribute("class", "months");
    } else {
        monthsEl.setAttribute("class", "months active");
    }
    
    // Переключаем атрибут data-active между панелями month-a и month-b
    var monthA = document.querySelector(".month-a");
    var monthB = document.querySelector(".month-b");
    if ("true" === monthA.getAttribute("data-active")) {
        monthA.setAttribute("data-active", false);
        monthB.setAttribute("data-active", true);
    } else {
        monthA.setAttribute("data-active", true);
        monthB.setAttribute("data-active", false);
    }
    
    // С задержкой добавляем класс active к заголовку календаря (для анимации)
    setTimeout(function() {
        document.querySelector(".calendar .header").setAttribute("class", "header active");
    }, 200);
    
    // Устанавливаем тему страницы по названию активного месяца (в нижнем регистре)
    var activeMonthIndex = document.querySelector('[data-active="true"] .render').getAttribute("data-month");
    document.querySelector("body").setAttribute("data-theme", this.Months[activeMonthIndex].toLowerCase())
};

/**
 * Основной метод построения календаря.
 * Генерирует HTML-сетку дней недели и дней месяца.
 * @param {number} year - Год
 * @param {number} month - Месяц (0-11)
 */
Calendar.prototype.Calendar = function(year, month) {
    // Сохраняем год и месяц, если переданы числа
    if (typeof year === "number") this.CurrentYear = year;
    if (typeof month === "number") this.CurrentMonth = month;
    
    var year = this.CurrentYear;
    var month = this.CurrentMonth;
    
    // Текущая дата для выделения "сегодня"
    var today = new Date();
    var currentDay = today.getDate();
    var currentMonth = today.getMonth();
    var currentYear = today.getFullYear();
    
    // День недели первого числа месяца (0=воскресенье, 1=понедельник, ..., 6=суббота)
    var firstDayOfWeek = new Date(year, month, 1).getDay();
    
    // Количество дней в текущем месяце
    var daysInMonth = new Date(year, month + 1, 0).getDate();
    
    // Количество дней в предыдущем месяце (для "хвоста" дней прошлого месяца)
    var daysInPrevMonth;
    if (month === 0) {
        daysInPrevMonth = new Date(year - 1, 11, 0).getDate();
    } else {
        daysInPrevMonth = new Date(year, month, 0).getDate();
    }
    
    // Заголовок месяца: "Январь &nbsp; 2026"
    var headerHtml = "<span>" + this.Months[month] + " &nbsp; " + year + "</span>";
    
    // Начало таблицы календаря
    var html = '<div class="cl-table">';
    
    // Заголовок таблицы с днями недели
    html += '<div class="cl-row head">';
    for (var i = 0; i < 7; i++) {
        html += '<div class="cell">' + this.DaysOfWeek[i] + "</div>";
    }
    html += "</div>";
    
    // Смещение начала недели: getDay() возвращает 0 для воскресенья, 1 для понедельника...
    // Наш массив DaysOfWeek начинается с понедельника (индекс 0).
    // Вычисляем, сколько дней прошлого месяца показать в начале первой недели.
    var startOffset = (firstDayOfWeek + 6) % 7; // количество дней предыдущего месяца перед 1-м числом
    
    var dayCounter = 1; // Счётчик дней текущего месяца
    
    // Генерация строк календаря (максимум 6 недель)
    for (var week = 0; week < 6; week++) {
        html += '<div class="cl-row">';  // Начало строки недели
        for (var col = 0; col < 7; col++) {
            if (week === 0 && col < startOffset) {
                // Дни предыдущего месяца (в начале первой недели)
                var prevMonthDay = daysInPrevMonth - startOffset + col + 1;
                html += '<div class="cell disable">' + prevMonthDay + "</div>";
            }
            else if (dayCounter <= daysInMonth) {
                // Дни текущего месяца
                var isToday = (dayCounter === currentDay && this.CurrentMonth === currentMonth && this.CurrentYear === currentYear);
                html += '<div class="cell' + (isToday ? " active" : "") + '"><span>' + dayCounter + "</span></div>";
                dayCounter++;
            }
            else {
                // Дни следующего месяца (в конце последней недели)
                var nextMonthDay = dayCounter - daysInMonth;
                html += '<div class="cell disable">' + nextMonthDay + "</div>";
                dayCounter++;
            }
        }
        html += "</div>"  // Конец строки недели
        
        // Если все дни месяца уже выведены, можно прекратить генерацию строк
        if (dayCounter > daysInMonth) {
            // Проверяем, что текущая строка уже заполнена днями следующего месяца до конца
            // (цикл for(col) уже довёл dayCounter до конца недели)
            break;
        }
    }
    
    html += "</div>";  // Конец таблицы
    
    // Обновляем заголовок месяца и года
    document.querySelector('[data-render="month-year"]').innerHTML = headerHtml;
    
    // Вставляем сгенерированный HTML в целевой элемент
    document.querySelector(this.divId).innerHTML = html;
    
    // Сохраняем данные месяца и года в атрибутах для JS
    document.querySelector(this.divId).setAttribute("data-date", this.Months[this.CurrentMonth] + " - " + this.CurrentYear);
    document.querySelector(this.divId).setAttribute("data-month", this.CurrentMonth)
};

/**
 * Инициализация календаря при загрузке страницы.
 * Создаёт экземпляр Calendar, отображает текущий месяц,
 * навешивает обработчики кликов на кнопки prev/next.
 */
window.onload = function() {
    // Создаём календарь с целевым элементом .render-a и форматом "M"
    var calendar = new Calendar({
        RenderID: ".render-a",
        Format: "M"
    });
    
    calendar.showCurrent();     // Первичная отрисовка
    calendar.checkActive();     // Начальная настройка активной панели
    
    // Находим все кнопки навигации в заголовке календаря
    var buttons = document.querySelectorAll(".header [data-action]");
    
    for (var i = 0; i < buttons.length; i++) {
        buttons[i].onclick = function() {
            // Сбрасываем класс заголовка перед анимацией
            document.querySelector(".calendar .header").setAttribute("class", "header");
            
            // Если идет анимация переключения — игнорируем клик
            if (document.querySelector(".months").getAttribute("data-loading") == "true") {
                document.querySelector(".calendar .header").setAttribute("class", "header active");
                return false;
            }
            
            var direction;
            document.querySelector(".months").setAttribute("data-loading", "true");  // Блокировка повторных кликов
            
            // Определяем направление: назад или вперёд
            if (this.getAttribute("data-action").includes("prev")) {
                calendar.prevMonth();
                direction = "left";
            } else {
                calendar.nextMonth();
                direction = "right";
            }
            
            calendar.checkActive();  // Переключаем панели
            
            // Устанавливаем направление анимации
            document.querySelector(".months").setAttribute("data-flow", direction);
            
            // После завершения CSS-перехода убираем флаг загрузки
            var activeMonth = document.querySelector('.month[data-active="true"]');
            activeMonth.addEventListener("webkitTransitionEnd", function() {
                document.querySelector(".months").removeAttribute("data-loading")
            });
            activeMonth.addEventListener("transitionend", function() {
                document.querySelector(".months").removeAttribute("data-loading")
            })
        }
    }
};
