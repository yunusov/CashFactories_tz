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
    
    // Названия дней недели (по умолчанию на русском)
    this.DaysOfWeek = t.DaysOfWeek ? t.DaysOfWeek : ["ПН.", "ВТ.", "СР.", "ЧТ.", "ПТ.", "СБ.", "ВС."];
    
    // Названия месяцев (по умолчанию на русском)
    this.Months = t.Months ? t.Months : ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"];
    
    // Текущая дата для инициализации
    var e = new Date;
    this.CurrentMonth = e.getMonth();      // Текущий месяц (0-11)
    this.CurrentYear = e.getFullYear();    // Текущий год
    
    var r = t.Format;
    // Формат заголовка: берет первый символ и делает заглавным ("M" по умолчанию)
    this.f = "string" == typeof r ? r.charAt(0).toUpperCase() : "M"
};

/**
 * Переход к следующему месяцу.
 * Если ноябрь (11), переходит к январю следующего года.
 * Иначе инкрементирует месяц.
 */
Calendar.prototype.nextMonth = function() {
    11 == this.CurrentMonth ? (this.CurrentMonth = 0, this.CurrentYear = this.CurrentYear + 1) : this.CurrentMonth = this.CurrentMonth + 1;
    this.divId = '[data-active="false"] .render';  // Целевой элемент для отрисовки — неактивная панель
    this.showCurrent()
};

/**
 * Переход к предыдущему месяцу.
 * Если январь (0), переходит к декабрю предыдущего года.
 * Иначе декрементирует месяц.
 */
Calendar.prototype.prevMonth = function() {
    0 == this.CurrentMonth ? (this.CurrentMonth = 11, this.CurrentYear = this.CurrentYear - 1) : this.CurrentMonth = this.CurrentMonth - 1;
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
    1 == document.querySelector(".months").getAttribute("class").includes("active") ? document.querySelector(".months").setAttribute("class", "months") : document.querySelector(".months").setAttribute("class", "months active");
    
    // Переключаем атрибут data-active между панелями month-a и month-b
    "true" == document.querySelector(".month-a").getAttribute("data-active") ? 
        (document.querySelector(".month-a").setAttribute("data-active", !1), document.querySelector(".month-b").setAttribute("data-active", !0)) : 
        (document.querySelector(".month-a").setAttribute("data-active", !0), document.querySelector(".month-b").setAttribute("data-active", !1));
    
    // С задержкой добавляем класс active к заголовку календаря (для анимации)
    setTimeout(function() {
        document.querySelector(".calendar .header").setAttribute("class", "header active")
    }, 200);
    
    // Устанавливаем тему страницы по названию активного месяца (в нижнем регистре)
    document.querySelector("body").setAttribute("data-theme", this.Months[document.querySelector('[data-active="true"] .render').getAttribute("data-month")].toLowerCase())
};

/**
 * Основной метод построения календаря.
 * Генерирует HTML-сетку дней недели и дней месяца.
 * @param {number} t - Год
 * @param {number} e - Месяц (0-11)
 */
Calendar.prototype.Calendar = function(t, e) {
    // Сохраняем год и месяц, если переданы числа
    "number" == typeof t && (this.CurrentYear = t);
    "number" == typeof t && (this.CurrentMonth = e);
    
    // Текущие дата, месяц и год для выделения "сегодня"
    var r = (new Date).getDate();      // Текущий день
    var n = (new Date).getMonth();     // Текущий месяц
    var a = (new Date).getFullYear();  // Текущий год
    
    // День недели первого числа месяца (0=воскресенье ... 6=суббота)
    var o = new Date(t, e, 1).getDay();
    
    // Последний день текущего месяца
    var i = new Date(t, e + 1, 0).getDate();
    
    // Последний день предыдущего месяца (для "хвоста" дней прошлого месяца)
    var u = 0 == e ? new Date(t - 1, 11, 0).getDate() : new Date(t, e, 0).getDate();
    
    // Заголовок месяца: "Январь &nbsp; 2026"
    var s = "<span>" + this.Months[e] + " &nbsp; " + t + "</span>";
    
    // Начало таблицы календаря
    var d = '<div class="cl-table">';
    
    // Заголовок таблицы с днями недели
    d += '<div class="cl-row head">';
    for (var c = 0; c < 7; c++) d += '<div class="cell">' + this.DaysOfWeek[c] + "</div>";
    d += "</div>";
    
    // Генерация строк календаря (максимум 6 недель)
    for (var h, l = dm = "M" == this.f ? 1 : 0 == o ? -5 : 2, v = (c = 0, 0); v < 6; v++) {
        d += '<div class="cl-row">';  // Начало строки недели
        for (var m = 0; m < 7; m++) {
            // h — порядковый номер дня в текущем месяце
            if ((h = c + dm - o) < 1) {
                // Дни предыдущего месяца (в начале первой недели)
                d += '<div class="cell disable">' + (u - o + l++) + "</div>";
            }
            else if (h > i) {
                // Дни следующего месяца (в конце последней недели)
                d += '<div class="cell disable">' + l++ + "</div>";
            }
            else {
                // Текущий день месяца
                d += '<div class="cell' + (r == h && this.CurrentMonth == n && this.CurrentYear == a ? " active" : "") + '"><span>' + h + "</span></div>";
                l = 1  // Сбрасываем счетчик для дней следующего месяца
            }
            
            // Если прошли все 7 дней и дошли до последнего числа — прерываем цикл недель
            c % 7 == 6 && h >= i && (v = 10);
            c++
        }
        d += "</div>"  // Конец строки недели
    }
    
    d += "</div>";  // Конец таблицы
    
    // Обновляем заголовок месяца и года
    document.querySelector('[data-render="month-year"]').innerHTML = s;
    
    // Вставляем сгенерированный HTML в целевой элемент
    document.querySelector(this.divId).innerHTML = d;
    
    // Сохраняем данные месяца и года в атрибутах для JS
    document.querySelector(this.divId).setAttribute("data-date", this.Months[e] + " - " + t);
    document.querySelector(this.divId).setAttribute("data-month", e)
};

/**
 * Инициализация календаря при загрузке страницы.
 * Создаёт экземпляр Calendar, отображает текущий месяц,
 * навешивает обработчики кликов на кнопки prev/next.
 */
window.onload = function() {
    // Создаём календарь с целевым элементом .render-a и форматом "M"
    var t = new Calendar({
        RenderID: ".render-a",
        Format: "M"
    });
    
    t.showCurrent();     // Первичная отрисовка
    t.checkActive();     // Начальная настройка активной панели
    
    // Находим все кнопки навигации в заголовке календаря
    var e = document.querySelectorAll(".header [data-action]");
    
    for (i = 0; i < e.length; i++) {
        e[i].onclick = function() {
            // Сбрасываем класс заголовка перед анимацией
            document.querySelector(".calendar .header").setAttribute("class", "header");
            
            // Если идет анимация переключения — игнорируем клик
            if (document.querySelector(".months").getAttribute("data-loading") == "true") {
                return document.querySelector(".calendar .header").setAttribute("class", "header active"), !1;
            }
            
            var e;
            document.querySelector(".months").setAttribute("data-loading", "true");  // Блокировка повторных кликов
            
            // Определяем направление: назад или вперёд
            if (this.getAttribute("data-action").includes("prev")) {
                t.prevMonth();
                e = "left";
            } else {
                t.nextMonth();
                e = "right";
            }
            
            t.checkActive();  // Переключаем панели
            
            // Устанавливаем направление анимации
            document.querySelector(".months").setAttribute("data-flow", e);
            
            // После завершения CSS-перехода убираем флаг загрузки
            document.querySelector('.month[data-active="true"]').addEventListener("webkitTransitionEnd", function() {
                document.querySelector(".months").removeAttribute("data-loading")
            });
            document.querySelector('.month[data-active="true"]').addEventListener("transitionend", function() {
                document.querySelector(".months").removeAttribute("data-loading")
            })
        }
    }
};
