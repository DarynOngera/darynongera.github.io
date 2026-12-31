(function () {
    const STORAGE_KEY = 'theme';
    const THEME_ATTR = 'data-theme';

    function storedTheme() {
        try {
            const value = localStorage.getItem(STORAGE_KEY);
            return value === 'light' || value === 'dark' ? value : null;
        } catch (e) {
            return null;
        }
    }

    function systemTheme() {
        try {
            return window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
        } catch (e) {
            return 'dark';
        }
    }

    function resolveTheme() {
        return storedTheme() || systemTheme();
    }

    function applyTheme(theme) {
        document.documentElement.setAttribute(THEME_ATTR, theme);
        document.documentElement.style.colorScheme = theme;
        updateIcons(theme);
    }

    function persistTheme(theme) {
        try {
            localStorage.setItem(STORAGE_KEY, theme);
        } catch (e) {
            /* ignore quota / private mode */
        }
        applyTheme(theme);
    }

    function updateIcons(theme) {
        const toggles = document.querySelectorAll('.theme-toggle');
        toggles.forEach(function (toggle) {
            const sun = toggle.querySelector('.sun-icon');
            const moon = toggle.querySelector('.moon-icon');
            if (sun && moon) {
                if (theme === 'dark') {
                    sun.classList.remove('active');
                    moon.classList.add('active');
                } else {
                    sun.classList.add('active');
                    moon.classList.remove('active');
                }
            }
            toggle.setAttribute('aria-label', theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
            toggle.setAttribute('aria-pressed', theme === 'dark' ? 'true' : 'false');
        });
    }

    function toggleTheme() {
        const next = resolveTheme() === 'light' ? 'dark' : 'light';
        persistTheme(next);
    }

    applyTheme(resolveTheme());

    document.addEventListener('DOMContentLoaded', function () {
        document.querySelectorAll('.theme-toggle').forEach(function (toggle) {
            toggle.addEventListener('click', toggleTheme);
        });
        updateIcons(resolveTheme());
    });

    try {
        window.matchMedia('(prefers-color-scheme: light)').addEventListener('change', function () {
            if (!storedTheme()) {
                applyTheme(systemTheme());
            }
        });
    } catch (e) {
        /* matchMedia unavailable */
    }
})();
