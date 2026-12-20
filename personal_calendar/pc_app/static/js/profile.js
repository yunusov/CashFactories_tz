function toggleEditProfile(enable) {
    const view = document.getElementById('profile-view');
    const edit = document.getElementById('profile-edit');
    const btn = document.querySelector('button[onclick="toggleEditProfile(true)"]');

    if (enable) {
        view.style.display = 'none';
        edit.style.display = 'block';
        if (btn) btn.style.display = 'none';
        initInterestTags();
    } else {
        view.style.display = 'block';
        edit.style.display = 'none';
        if (btn) btn.style.display = '';
    }
}

 /* ---------- Автодополнение интересов без перезагрузки ---------- */
let autocompleteTimeout;
let interestsAutocompleteInited = false;

function initInterestsAutocomplete() {
    if (interestsAutocompleteInited) {alert("111"); return;}
    interestsAutocompleteInited = true;

    const interestInput = document.getElementById('interestInput');
    const interestList = document.getElementById('interestList');
    if (!interestInput || !interestList) return;
    const baseUrl = window.PROFILE_URLS?.interests_autocomplete || window.URLS?.interests_autocomplete;

    interestInput.addEventListener('input', function () {
        const q = this.value.trim();
        if (q.length < 1) {
            interestList.innerHTML = '';
            return;
        }

        clearTimeout(autocompleteTimeout);
        autocompleteTimeout = setTimeout(async () => {
            try {
                const url = `${baseUrl}?q=${encodeURIComponent(q)}`;
                const resp = await fetch(url);
                const data = await resp.json();

                interestList.innerHTML = '';
                (data.results || []).forEach(item => {
                    const opt = document.createElement('option');
                    opt.value = item.name;
                    interestList.appendChild(opt);
                });
            } catch (e) {
                console.error('Ошибка автодополнения интересов:', e);
            }
        }, 300);
    });
}

/* ---------- Управление тегами интересов ---------- */
let currentInterests = [];
let tagsInited = false;

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function initInterestTags() {
    if (tagsInited) return;
    tagsInited = true;

    const container = document.getElementById('interestTagsContainer');
    const input = document.getElementById('interestInput');
    const hidden = document.getElementById('interestsHidden');

    if (!container || !input || !hidden) {
        console.warn('initInterestTags: элементы не найдены', { container, input, hidden });
        return;
    }

    const initial = hidden.value ? hidden.value.split(',').filter(Boolean) : [];
    currentInterests = [...initial];
    renderTags();

    input.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            addInterest(input.value.trim());
            input.value = '';
        } else if (e.key === ',' || e.key === ';') {
            e.preventDefault();
            addInterest(input.value.trim());
            input.value = '';
        }
    });

    input.addEventListener('blur', function () {
        if (input.value.trim()) {
            addInterest(input.value.trim());
            input.value = '';
        }
    });

    initInterestsAutocomplete();
}

function addInterest(value) {
    if (!value) return;
    if (currentInterests.includes(value)) return;
    currentInterests.push(value);
    renderTags();
}

function removeInterest(value) {
    currentInterests = currentInterests.filter(v => v !== value);
    renderTags();
}

function renderTags() {
    const container = document.getElementById('interestTagsContainer');
    const hidden = document.getElementById('interestsHidden');

    if (!container || !hidden) return;

    container.querySelectorAll('.interest-tag').forEach(el => el.remove());

    currentInterests.forEach(val => {
        const tag = document.createElement('span');
        tag.className = 'interest-tag badge bg-primary text-white me-1 mb-1';
        tag.style.cursor = 'pointer';
        tag.style.fontSize = '0.85rem';
        tag.innerHTML = `<i class="bi bi-tag me-1"></i>${escapeHtml(val)} `;

        const removeBtn = document.createElement('i');
        removeBtn.className = 'bi bi-x-circle-fill text-danger';
        removeBtn.style.fontSize = '0.9rem';
        removeBtn.style.marginLeft = '4px';
        removeBtn.style.cursor = 'pointer';
        removeBtn.title = 'Удалить';
        removeBtn.onclick = (e) => {
            e.preventDefault();
            e.stopPropagation();
            removeInterest(val);
        };
        tag.appendChild(removeBtn);
        container.appendChild(tag);
    });

    hidden.value = currentInterests.join(',');
}

// Инициализация, если редактирование уже открыто при загрузке
document.addEventListener('DOMContentLoaded', function () {
    const edit = document.getElementById('profile-edit');
    if (edit && edit.style.display !== 'none') {
        initInterestTags();
    }
});