const savedTheme = localStorage.getItem('theme') || 'light';
document.documentElement.setAttribute('data-bs-theme', savedTheme);

document.addEventListener('DOMContentLoaded', function () {
    const toggle = document.querySelector('#theme-toggle');
    const icon = document.querySelector('#theme-icon');

    function showIcon(theme) {
        icon.className = theme === 'dark' ? 'bi bi-moon-stars-fill' : 'bi bi-sun-fill';
    }

    toggle.checked = savedTheme === 'dark';
    showIcon(savedTheme);

    toggle.addEventListener('change', function () {
        const theme = toggle.checked ? 'dark' : 'light';
        document.documentElement.setAttribute('data-bs-theme', theme);
        localStorage.setItem('theme', theme);
        showIcon(theme);
    });
});