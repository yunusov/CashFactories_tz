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
    this.SelectedDate = null;                // Выбранная дата пользователем {year, month, day}
    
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
    this.divId = '[data-active="false"] .render';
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
 */
Calendar.prototype.showCurrent = function() {
    this.Calendar(this.CurrentYear, this.CurrentMonth)
};

/**
 * Переключение активной панели месяцев (между month-a и month-b)
 * для анимации смены месяца.
 */
Calendar.prototype.checkActive = function() {
    var monthsEl = document.querySelector(".months");
    if (monthsEl.getAttribute("class").includes("active")) {
        monthsEl.setAttribute("class", "months");
    } else {
        monthsEl.setAttribute("class", "months active");
    }
    
    var monthA = document.querySelector(".month-a");
    var monthB = document.querySelector(".month-b");
    if ("true" === monthA.getAttribute("data-active")) {
        monthA.setAttribute("data-active", false);
        monthB.setAttribute("data-active", true);
    } else {
        monthA.setAttribute("data-active", true);
        monthB.setAttribute("data-active", false);
    }
    
    setTimeout(function() {
        document.querySelector(".calendar .header").setAttribute("class", "header active")
    }, 200);
    
    var activeMonthIndex = document.querySelector('[data-active="true"] .render').getAttribute("data-month");
    document.querySelector("body").setAttribute("data-theme", this.Months[activeMonthIndex].toLowerCase())
};

/**
 * Основной метод построения календаря.
 * @param {number} year - Год
 * @param {number} month - Месяц (0-11)
 */
Calendar.prototype.Calendar = function(year, month) {
    if (typeof year === "number") this.CurrentYear = year;
    if (typeof month === "number") this.CurrentMonth = month;
    
    var year = this.CurrentYear;
    var month = this.CurrentMonth;
    
    var today = new Date();
    var currentDay = today.getDate();
    var currentMonth = today.getMonth();
    var currentYear = today.getFullYear();
    
    var firstDayOfWeek = new Date(year, month, 1).getDay();
    var daysInMonth = new Date(year, month + 1, 0).getDate();
    var daysInPrevMonth;
    if (month === 0) {
        daysInPrevMonth = new Date(year - 1, 11, 0).getDate();
    } else {
        daysInPrevMonth = new Date(year, month, 0).getDate();
    }
    
    var headerHtml = "<span>" + this.Months[month] + " &nbsp; " + year + "</span>";
    var html = '<div class="cl-table">';
    
    // Вычисляем месяцы и годы для дней соседних месяцев
    var prevMonth = month - 1, prevYear = year;
    if (prevMonth < 0) { prevMonth = 11; prevYear = year - 1; }
    var nextMonth = month + 1, nextYear = year;
    if (nextMonth > 11) { nextMonth = 0; nextYear = year + 1; }
    
    html += '<div class="cl-row head">';
    for (var i = 0; i < 7; i++) {
        html += '<div class="cell">' + this.DaysOfWeek[i] + "</div>";
    }
    html += "</div>";
    
    var startOffset = (firstDayOfWeek + 6) % 7;
    var dayCounter = 1;
    
    for (var week = 0; week < 6; week++) {
        html += '<div class="cl-row">';
        for (var col = 0; col < 7; col++) {
            if (week === 0 && col < startOffset) {
                var prevMonthDay = daysInPrevMonth - startOffset + col + 1;
                html += '<div class="cell disable" data-year="' + prevYear + '" data-month="' + prevMonth + '" data-day="' + prevMonthDay + '">' + prevMonthDay + "</div>";
            }
            else if (dayCounter <= daysInMonth) {
                var isToday = (dayCounter === currentDay && this.CurrentMonth === currentMonth && this.CurrentYear === currentYear);
                var isSelected = (this.SelectedDate && 
                                 dayCounter === this.SelectedDate.day && 
                                 this.CurrentMonth === this.SelectedDate.month && 
                                 this.CurrentYear === this.SelectedDate.year);
                
                html += '<div class="cell' + 
                    (isToday ? " active" : "") + 
                    (isSelected ? " selected" : "") + 
                    '" data-year="' + year + '" data-month="' + month + '" data-day="' + dayCounter + '"><span>' + dayCounter + "</span></div>";
                dayCounter++;
            }
            else {
                var nextMonthDay = dayCounter - daysInMonth;
                html += '<div class="cell disable" data-year="' + nextYear + '" data-month="' + nextMonth + '" data-day="' + nextMonthDay + '">' + nextMonthDay + "</div>";
                dayCounter++;
            }
        }
        html += "</div>";
        
        if (dayCounter > daysInMonth) {
            break;
        }
    }
    
    html += "</div>";
    
    document.querySelector('[data-render="month-year"]').innerHTML = headerHtml;
    document.querySelector(this.divId).innerHTML = html;
    document.querySelector(this.divId).setAttribute("data-date", this.Months[this.CurrentMonth] + " - " + this.CurrentYear);
    document.querySelector(this.divId).setAttribute("data-month", this.CurrentMonth)
    
    // Навешиваем обработчики кликов на ячейки дней текущего месяца
    var self = this;
    var cells = document.querySelectorAll(this.divId + " .cell");
    cells.forEach(function(cell) {
        cell.onclick = function() {
            // Убираем выделение со всех ячеек календаря
            document.querySelectorAll(".calendar .cell.selected").forEach(function(el) {
                el.classList.remove("selected");
            });
            
            // Получаем данные даты из атрибутов
            var clickYear = parseInt(cell.getAttribute("data-year"));
            var clickMonth = parseInt(cell.getAttribute("data-month"));
            var clickDay = parseInt(cell.getAttribute("data-day"));
            
            // Сохраняем выбранную дату
            self.SelectedDate = {
                year: clickYear,
                month: clickMonth,
                day: clickDay
            };
            
            // Если это день соседнего месяца — переключаем календарь на этот месяц
            if (clickYear !== self.CurrentYear || clickMonth !== self.CurrentMonth) {
                self.CurrentYear = clickYear;
                self.CurrentMonth = clickMonth;
                self.divId = '[data-active="false"] .render';
                self.showCurrent();
                self.checkActive();
            } else {
                // Иначе просто выделяем дату
                cell.classList.add("selected");
            }
            console.log("Выбрана дата:", self.SelectedDate);
        };
    });
};

/**
 * Инициализация календаря при загрузке страницы.
 */
window.onload = function() {
    var calendar = new Calendar({
        RenderID: ".render-a",
        Format: "M"
    });

    window.calendarInstance = calendar;

    calendar.showCurrent();
    calendar.checkActive();
    
    var buttons = document.querySelectorAll(".header [data-action]");
    
    for (var i = 0; i < buttons.length; i++) {
        buttons[i].onclick = function() {
            document.querySelector(".calendar .header").setAttribute("class", "header");
            
            if (document.querySelector(".months").getAttribute("data-loading") == "true") {
                document.querySelector(".calendar .header").setAttribute("class", "header active");
                return false;
            }
            
            var direction;
            document.querySelector(".months").setAttribute("data-loading", "true");
            
            if (this.getAttribute("data-action").includes("prev")) {
                calendar.prevMonth();
                direction = "left";
            } else {
                calendar.nextMonth();
                direction = "right";
            }
            
            calendar.checkActive();
            document.querySelector(".months").setAttribute("data-flow", direction);
            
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
