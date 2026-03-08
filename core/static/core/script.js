document.addEventListener('DOMContentLoaded', () => {
    function initTheme() {
        document.documentElement.setAttribute('data-theme', 'dark');
        localStorage.setItem('theme', 'dark');
        updateThemeToggleIcons('dark');
    }

    function toggleTheme() {
        document.documentElement.setAttribute('data-theme', 'dark');
        localStorage.setItem('theme', 'dark');
        updateThemeToggleIcons('dark');
    }

    function updateThemeToggleIcons(theme) {
        document.querySelectorAll('.theme-toggle-btn i').forEach(icon => {
            icon.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-stars-fill';
        });
    }

    // Initialize theme immediately
    initTheme();

    window.toggleTheme = toggleTheme;

    function applyThemeConfig(theme) {
        if (!theme || typeof theme !== 'object') return;
        const root = document.documentElement;
        const isDark = root.getAttribute('data-theme') === 'dark';

        // We only override primary/accent colors from the booth config. 
        // Surface and backgrounds are handled by the global theme system (CSS variables).
        const primary = theme.theme_primary || '#8257e5';
        const deep = theme.theme_deep || '#6a44bf';
        const accent = theme.theme_accent || '#9d6fff';

        root.style.setProperty('--primary-purple', primary);
        root.style.setProperty('--primary-purple-deep', deep);
        root.style.setProperty('--border-purple', primary);

        let styleEl = document.getElementById('runtime-theme-override');
        if (!styleEl) {
            styleEl = document.createElement('style');
            styleEl.id = 'runtime-theme-override';
            document.head.appendChild(styleEl);
        }

        // Refined overrides that respect the global theme for backgrounds
        styleEl.textContent = `
            .btn-get-started, .nav-item.active, .plan-badge, .filter-chip.active { background: linear-gradient(135deg, ${primary} 0%, ${deep} 100%) !important; color: #ffffff !important; }
            .admin-chat-float, .expo-visit-btn, .booth-action-nav .chat-mvp-btn { background: linear-gradient(180deg, ${accent} 0%, ${accent} 55%, ${accent} 100%) !important; border-color: ${accent} !important; color: #ffffff !important; }
            .booth-action-nav .chat-mvp-btn span, .booth-action-nav .chat-mvp-btn i { color: #ffffff !important; }
            .tag-admin, .tag-visitor, .plan-cta { border-color: ${primary} !important; color: ${isDark ? primary : deep} !important; }
            .like-btn.liked, .product-like-btn.liked { background: linear-gradient(135deg, ${primary} 0%, ${deep} 100%) !important; border-color: ${deep} !important; color: #ffffff !important; }
        `;
    }

    function loadThemeConfig() {
        fetch('/theme-config/', { credentials: 'same-origin' })
            .then((r) => (r.ok ? r.json() : null))
            .then((data) => {
                if (data) applyThemeConfig(data);
            })
            .catch(() => { });
    }

    loadThemeConfig();

    function runWhenIdle(fn) {
        if (window.requestIdleCallback) {
            window.requestIdleCallback(fn, { timeout: 800 });
            return;
        }
        setTimeout(fn, 120);
    }

    function initMediaViewer() {
        const lb = document.createElement('div');
        lb.className = 'media-lightbox';
        lb.innerHTML = `
            <button type="button" class="media-lightbox-close" aria-label="Close">
                <i class="bi bi-x-lg"></i>
            </button>
            <img class="media-lightbox-content" alt="Preview">
        `;
        document.body.appendChild(lb);
        const lbImg = lb.querySelector('.media-lightbox-content');
        const closeBtn = lb.querySelector('.media-lightbox-close');

        const close = () => lb.classList.remove('show');
        closeBtn.addEventListener('click', close);
        lb.addEventListener('click', (e) => {
            if (e.target === lb) close();
        });

        const blockSelectors = ['.logo-box', '.bottom-nav-fixed', '.nav-item', '.btn', '.mobile-back-icon', '.product-card-min', '.expo-card', '.video-card'];
        document.querySelectorAll('img').forEach((img) => {
            if (blockSelectors.some((s) => img.closest(s))) return;
            img.classList.add('media-viewable');
            img.addEventListener('click', (e) => {
                e.preventDefault();
                e.stopPropagation();
                if (!img.src) return;
                lbImg.src = img.src;
                lb.classList.add('show');
            });
        });

        document.querySelectorAll('video').forEach((video) => {
            video.addEventListener('click', (e) => {
                e.stopPropagation();
                if (video.requestFullscreen) {
                    video.requestFullscreen();
                } else if (video.webkitEnterFullscreen) {
                    video.webkitEnterFullscreen();
                }
            });
        });
    }

    runWhenIdle(initMediaViewer);

    // Logo is display-only (no click actions).

    function copyToClipboard(text) {
        if (navigator.clipboard && navigator.clipboard.writeText) {
            return navigator.clipboard.writeText(text);
        }
        return new Promise((resolve, reject) => {
            try {
                const ta = document.createElement('textarea');
                ta.value = text;
                ta.setAttribute('readonly', '');
                ta.style.position = 'absolute';
                ta.style.left = '-9999px';
                document.body.appendChild(ta);
                ta.select();
                document.execCommand('copy');
                document.body.removeChild(ta);
                resolve();
            } catch (err) {
                reject(err);
            }
        });
    }

    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    document.querySelectorAll('.share-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
            const shareUrl = btn.dataset.shareUrl
                ? `${window.location.origin}${btn.dataset.shareUrl}`
                : window.location.href;
            copyToClipboard(shareUrl).then(() => {
                const icon = btn.querySelector('i.bi');
                if (!icon) return;
                const old = icon.className;
                icon.className = 'bi bi-check-circle-fill';
                setTimeout(() => {
                    icon.className = old;
                }, 1200);
            });
        });
    });

    document.querySelectorAll('.like-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
            const canLike = btn.dataset.canLike === '1';
            if (!canLike) {
                window.location.href = '/login';
                return;
            }
            const boothId = btn.dataset.boothId;
            if (!boothId) return;
            const fd = new FormData();
            fd.append('booth_id', boothId);
            fetch('/booth/toggle-like/', {
                method: 'POST',
                headers: { 'X-CSRFToken': getCookie('csrftoken') },
                body: fd,
            })
                .then(r => r.json())
                .then(data => {
                    if (data.success) {
                        btn.classList.toggle('liked', !!data.liked);
                    }
                });
        });
    });

    // Auto-apply Bootstrap fill icons for buttons that have no icon.
    function getFillIconByLabel(label) {
        const t = (label || '').toLowerCase();
        if (t.includes('back')) return 'bi-arrow-left-circle-fill';
        if (t.includes('dashboard')) return 'bi-grid-1x2-fill';
        if (t.includes('home')) return 'bi-house-door-fill';
        if (t.includes('save') || t.includes('submit') || t.includes('create') || t.includes('confirm')) return 'bi-check-circle-fill';
        if (t.includes('register') || t.includes('account') || t.includes('join')) return 'bi-person-plus-fill';
        if (t.includes('login') || t.includes('log in') || t.includes('sign in')) return 'bi-person-check-fill';
        if (t.includes('chat') || t.includes('message') || t.includes('meet')) return 'bi-chat-dots-fill';
        if (t.includes('buy')) return 'bi-bag-fill';
        if (t.includes('visit') || t.includes('open') || t.includes('preview') || t.includes('explore')) return 'bi-eye-fill';
        if (t.includes('upgrade')) return 'bi-arrow-up-circle-fill';
        return 'bi-circle-fill';
    }

    function injectFillIconsToButtons() {
        const targets = document.querySelectorAll(
            'button.btn, a.btn, button.btn-primary, a.btn-primary, button.btn-outline, a.btn-outline, button.btn-plain, a.btn-plain, button.btn-chat, a.btn-chat, button.btn-inquiry, a.btn-inquiry, button.btn-ask, a.btn-ask'
        );
        targets.forEach((el) => {
            if (el.classList.contains('nav-item')) return;
            if (el.classList.contains('x-close-btn')) return;
            if (el.classList.contains('btn-search-trigger')) return;
            if (el.classList.contains('btn-search-cancel')) return;
            if (el.classList.contains('profile-btn')) return;
            if (el.querySelector('i.bi')) return;
            const icon = document.createElement('i');
            icon.className = `bi ${getFillIconByLabel(el.textContent)} auto-btn-icon`;
            icon.setAttribute('aria-hidden', 'true');
            el.prepend(icon);
            el.classList.add('auto-icon-applied');
        });
    }

    function upgradeButtonIconsToFill() {
        const replaceMap = {
            'bi-arrow-left': 'bi-arrow-left-circle-fill',
            'bi-grid': 'bi-grid-1x2-fill',
            'bi-chat': 'bi-chat-dots-fill',
            'bi-heart': 'bi-heart-fill',
            'bi-share': 'bi-share-fill',
            'bi-play-circle': 'bi-play-circle-fill',
            'bi-send': 'bi-send-fill',
            'bi-house-door': 'bi-house-door-fill'
        };
        const icons = document.querySelectorAll('button i.bi, a.btn i.bi, a.mobile-back-link i.bi');
        icons.forEach((icon) => {
            Object.entries(replaceMap).forEach(([fromClass, toClass]) => {
                if (icon.classList.contains(fromClass)) {
                    icon.classList.remove(fromClass);
                    icon.classList.add(toClass);
                }
            });
        });
    }

    runWhenIdle(() => {
        injectFillIconsToButtons();
        upgradeButtonIconsToFill();
    });

    // === Bottom Navigation Logic (Cute Bubble Animation) ===
    const navPill = document.querySelector('.bottom-nav-pill');
    const navItems = document.querySelectorAll('.nav-item');
    const indicator = document.querySelector('.nav-indicator');

    function updateIndicator() {
        const activeItem = document.querySelector('.nav-item.active');
        if (activeItem && indicator && navPill) {
            // Ensure the active item has finished its layout transition or force a reflow if needed
            // But usually, requestAnimationFrame or a small timeout helps sync with CSS transitions
            const pillRect = navPill.getBoundingClientRect();
            const itemRect = activeItem.getBoundingClientRect();

            // Calculate relative position
            const leftPos = itemRect.left - pillRect.left;

            indicator.style.left = `${leftPos}px`;
            indicator.style.width = `${itemRect.width}px`;
        }
    }

    // Initial position
    if (indicator) {
        // Short delay to ensure layout is ready
        setTimeout(updateIndicator, 100);
    }

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            // If already active, just ensure indicator is correct and return
            if (item.classList.contains('active')) {
                updateIndicator();
                return;
            }

            // Remove active from others
            navItems.forEach(i => i.classList.remove('active'));

            // Add to clicked
            item.classList.add('active');

            // Trigger indicator update with a small delay to allow CSS transition of width to start/complete
            // The active class changes width. CSS transition takes 0.3s. 
            // We need the indicator to follow the *final* width/position or animate with it.
            // Since the indicator itself transitions, we should update it immediately to the *target* position.
            // However, getBoundingClientRect might report the *current* frame's width during transition.
            // We need to calculate what the width WILL be, or rely on the fact that container width is dynamic.

            // Better approach: Wait for the flex layout to settle or use automatic layout
            // For now, let's try a small timeout to let the browser apply the 'active' class styles (width change)
            // But wait! CSS transition on .nav-item width takes 0.3s.
            // If we measure immediately, we get the 'start' width.
            // If we want the indicator to slide TO the new spot, we need the *final* spot.

            // To get the final dimensions immediately without waiting for transition:
            // This is tricky with CSS transitions. 
            // A quick fix is to update the indicator repeatedly or wait.
            // But simpler: The indicator glitch reported ("css error") might be due to the previous active item NOT shrinking fast enough?

            // Let's try updating immediately but also after a short delay to correct any mismatch.
            updateIndicator();
            setTimeout(updateIndicator, 50);
            setTimeout(updateIndicator, 300); // After transition

            // Navigation Handling (Optional: redirect if data-link exists)
            const link = item.getAttribute('data-link');
            if (link) {
                setTimeout(() => {
                    window.location.href = link;
                }, 400); // Navigate after jump starts
            }
        });
    });

    // === Dynamic Search Bar Logic ===
    const searchContainers = Array.from(document.querySelectorAll('.search-container'));
    const topNav = document.querySelector('.top-nav');

    function openSearch(container, input) {
        if (!container) return;
        container.classList.add('active');
        if (topNav) topNav.classList.add('search-active');
        if (input) {
            input.focus();
            input.click();
        }
    }

    function closeSearch(container, input) {
        if (!container) return;
        container.classList.remove('active');
        if (topNav) topNav.classList.remove('search-active');
        if (input) input.blur();
    }

    function filterSearch(container, input) {
        if (!container || !input) return;
        const query = (input.value || '').trim().toLowerCase();
        const scope = container.closest('.app-container')?.querySelector('.content-area') || document;
        const items = Array.from(scope.querySelectorAll('[data-search]'));
        if (!items.length) return;

        items.forEach(item => {
            const hay = (item.getAttribute('data-search') || '').toLowerCase();
            item.style.display = !query || hay.includes(query) ? '' : 'none';
        });

        // Hide empty product sections if any
        scope.querySelectorAll('.category-section').forEach(section => {
            const cards = Array.from(section.querySelectorAll('[data-search]'));
            const anyVisible = cards.some(c => c.style.display !== 'none');
            section.style.display = !query || anyVisible ? '' : 'none';
        });
    }

    searchContainers.forEach(container => {
        const searchTrigger = container.querySelector('.btn-search-trigger');
        const searchCancel = container.querySelector('.btn-search-cancel');
        const searchInput = container.querySelector('.search-input');

        if (searchTrigger) {
            searchTrigger.addEventListener('click', (e) => {
                e.stopPropagation();
                openSearch(container, searchInput);
            });
        }

        if (searchInput) {
            searchInput.addEventListener('focus', () => openSearch(container, searchInput));
            searchInput.addEventListener('input', () => filterSearch(container, searchInput));
        }

        if (searchCancel) {
            searchCancel.innerHTML = '<i class="bi bi-x-lg"></i>';
            searchCancel.setAttribute('aria-label', 'Close search');
            searchCancel.addEventListener('click', (e) => {
                e.stopPropagation();
                if (searchInput) {
                    searchInput.value = '';
                    filterSearch(container, searchInput);
                }
                closeSearch(container, searchInput);
            });
        }

        container.addEventListener('click', () => {
            if (!container.classList.contains('active')) {
                openSearch(container, searchInput);
            }
        });
    });

    // Close search on click outside
    document.addEventListener('click', (e) => {
        searchContainers.forEach(container => {
            const searchInput = container.querySelector('.search-input');
            if (container.classList.contains('active') && !container.contains(e.target)) {
                closeSearch(container, searchInput);
            }
        });
    });

    // Auto-collapse search on scroll
    window.addEventListener('scroll', () => {
        searchContainers.forEach(container => {
            if (container.classList.contains('active')) {
                closeSearch(container, container.querySelector('.search-input'));
            }
        });
    });

    // Re-calculate on resize
    window.addEventListener('resize', updateIndicator);

});
