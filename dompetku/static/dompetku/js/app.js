// DompetKu - Script Interaktivitas Shell, Modal, PIN, dan Aksesibilitas
document.addEventListener('DOMContentLoaded', () => {
  const body = document.body;

  // 1. Toggle Sidebar (Desktop collapse & Mobile/Tablet drawer)
  const sidebarToggleBtn = document.getElementById('sidebarToggleBtn');
  const sidebarBackdrop = document.getElementById('sidebarBackdrop');

  function isMobileViewport() {
    return window.innerWidth < 1200;
  }

  function syncSidebarAria() {
    if (!sidebarToggleBtn) return;
    const isToggled = body.classList.contains('toggle-sidebar');
    const expanded = isMobileViewport() ? isToggled : !isToggled;
    sidebarToggleBtn.setAttribute('aria-expanded', expanded ? 'true' : 'false');
    if (sidebarBackdrop) {
      sidebarBackdrop.classList.toggle('show', isMobileViewport() && isToggled);
    }
  }

  if (sidebarToggleBtn) {
    syncSidebarAria();
    sidebarToggleBtn.addEventListener('click', () => {
      body.classList.toggle('toggle-sidebar');
      syncSidebarAria();
    });
  }

  if (sidebarBackdrop) {
    sidebarBackdrop.addEventListener('click', () => {
      body.classList.remove('toggle-sidebar');
      syncSidebarAria();
      if (sidebarToggleBtn) sidebarToggleBtn.focus();
    });
  }

  window.addEventListener('resize', syncSidebarAria);

  // 2. Mobile Search Bar Toggle
  const searchToggleBtn = document.getElementById('searchToggleBtn');
  const searchBar = document.getElementById('headerSearchBar');
  const headerSearchInput = document.getElementById('headerSearchInput');

  if (searchToggleBtn && searchBar) {
    searchToggleBtn.addEventListener('click', () => {
      const willOpen = !searchBar.classList.contains('search-bar-show');
      searchBar.classList.toggle('search-bar-show', willOpen);
      searchToggleBtn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
      if (willOpen && headerSearchInput) {
        headerSearchInput.focus();
      }
    });
  }

  // 3. Header Dropdowns (Notifikasi & Profil)
  const dropdownConfigs = [
    { btn: document.getElementById('notifBellBtn'), menu: document.getElementById('notifDropdown') },
    { btn: document.getElementById('profileMenuBtn'), menu: document.getElementById('profileDropdown') },
  ].filter(item => item.btn && item.menu);

  function closeAllDropdowns(restoreFocusTo = null) {
    dropdownConfigs.forEach(({ btn, menu }) => {
      menu.classList.remove('show');
      btn.setAttribute('aria-expanded', 'false');
    });
    if (restoreFocusTo) {
      restoreFocusTo.focus();
    }
  }

  dropdownConfigs.forEach(({ btn, menu }) => {
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      const willOpen = !menu.classList.contains('show');
      closeAllDropdowns();
      if (willOpen) {
        menu.classList.add('show');
        btn.setAttribute('aria-expanded', 'true');
      }
    });
  });

  document.addEventListener('click', (e) => {
    const clickedInside = dropdownConfigs.some(
      ({ btn, menu }) => btn.contains(e.target) || menu.contains(e.target)
    );
    if (!clickedInside) {
      closeAllDropdowns();
    }
  });

  // 4. Accessible Modal Helper (Focus Trap + Escape + Focus Restore)
  let activeModal = null;
  let lastTriggerEl = null;
  let releaseFocusTrap = null;

  function trapFocus(modal, onClose) {
    const selector = 'button:not([disabled]), [href], input:not([disabled]):not([type="hidden"]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
    const focusable = Array.from(modal.querySelectorAll(selector));
    if (focusable.length === 0) return () => {};

    const first = focusable[0];
    const last = focusable[focusable.length - 1];

    function onKeydown(e) {
      if (e.key === 'Escape') {
        e.preventDefault();
        onClose();
        return;
      }
      if (e.key !== 'Tab') return;
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }

    modal.addEventListener('keydown', onKeydown);
    first.focus();
    return () => modal.removeEventListener('keydown', onKeydown);
  }

  window.openModal = function (modalId, triggerEl = null) {
    const modal = document.getElementById(modalId);
    if (!modal) return;
    if (activeModal && activeModal !== modal) {
      window.closeModal(activeModal.id);
    }
    lastTriggerEl = triggerEl || document.activeElement;
    activeModal = modal;
    modal.classList.add('active');
    modal.setAttribute('aria-hidden', 'false');
    releaseFocusTrap = trapFocus(modal, () => window.closeModal(modalId));
  };

  window.closeModal = function (modalId) {
    const modal = document.getElementById(modalId);
    if (!modal) return;
    modal.classList.remove('active');
    modal.setAttribute('aria-hidden', 'true');
    if (releaseFocusTrap) {
      releaseFocusTrap();
      releaseFocusTrap = null;
    }
    activeModal = null;
    if (lastTriggerEl && typeof lastTriggerEl.focus === 'function') {
      lastTriggerEl.focus();
      lastTriggerEl = null;
    }
  };

  document.querySelectorAll('.modal-backdrop').forEach((backdrop) => {
    backdrop.addEventListener('click', (e) => {
      if (e.target === backdrop) {
        window.closeModal(backdrop.id);
      }
    });
  });

  // Global Escape handler for modals, dropdowns, mobile search, and mobile sidebar
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    if (activeModal) {
      e.preventDefault();
      window.closeModal(activeModal.id);
      return;
    }
    const openDropdown = dropdownConfigs.find(({ menu }) => menu.classList.contains('show'));
    if (openDropdown) {
      closeAllDropdowns(openDropdown.btn);
      return;
    }
    if (searchBar && searchBar.classList.contains('search-bar-show')) {
      searchBar.classList.remove('search-bar-show');
      if (searchToggleBtn) {
        searchToggleBtn.setAttribute('aria-expanded', 'false');
        searchToggleBtn.focus();
      }
      return;
    }
    if (isMobileViewport() && body.classList.contains('toggle-sidebar')) {
      body.classList.remove('toggle-sidebar');
      syncSidebarAria();
      if (sidebarToggleBtn) sidebarToggleBtn.focus();
    }
  });

  // 5. Back to Top Button (DESIGN.md 4.6)
  const backToTopBtn = document.getElementById('backToTopBtn');
  if (backToTopBtn) {
    function toggleBackToTop() {
      backToTopBtn.classList.toggle('active', window.scrollY > 100);
    }
    window.addEventListener('scroll', toggleBackToTop, { passive: true });
    toggleBackToTop();

    backToTopBtn.addEventListener('click', () => {
      const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      window.scrollTo({ top: 0, behavior: reducedMotion ? 'auto' : 'smooth' });
    });
  }

  // 6. Form Loading Feedback (R-27)
  document.querySelectorAll('form[data-loading-text]').forEach((form) => {
    form.addEventListener('submit', () => {
      const submitBtn = form.querySelector('button[type="submit"]');
      if (!submitBtn || submitBtn.disabled) return;
      submitBtn.dataset.originalText = submitBtn.innerHTML;
      submitBtn.textContent = form.dataset.loadingText;
      submitBtn.setAttribute('aria-busy', 'true');
      submitBtn.disabled = true;
    });
  });

  window.addEventListener('pageshow', () => {
    document.querySelectorAll('form[data-loading-text] button[type="submit"]').forEach((btn) => {
      if (btn.dataset.originalText) {
        btn.innerHTML = btn.dataset.originalText;
        btn.removeAttribute('aria-busy');
        btn.disabled = false;
      }
    });
  });

  // 7. PIN 4-digit auto-advance & submit on login screen
  const pinDigits = document.querySelectorAll('.pin-digit');
  const fullPinInput = document.getElementById('fullPin');
  const pinForm = document.getElementById('pinForm');

  if (pinDigits.length > 0) {
    pinDigits[0].focus();

    function updateFullPin() {
      let combined = '';
      pinDigits.forEach((d) => {
        combined += d.value;
      });
      if (fullPinInput) fullPinInput.value = combined;
      if (combined.length === 4 && pinForm) {
        pinForm.submit();
      }
    }

    pinDigits.forEach((input, idx) => {
      input.addEventListener('input', (e) => {
        const val = e.target.value.replace(/\D/g, '');
        if (val.length >= 1) {
          input.value = val.slice(-1);
          if (idx < pinDigits.length - 1) {
            pinDigits[idx + 1].focus();
          }
        } else {
          input.value = '';
        }
        updateFullPin();
      });

      input.addEventListener('keydown', (e) => {
        if (e.key === 'Backspace' && !input.value && idx > 0) {
          pinDigits[idx - 1].focus();
        }
      });

      input.addEventListener('paste', (e) => {
        e.preventDefault();
        const pasteData = (e.clipboardData || window.clipboardData).getData('text').trim();
        if (/^\d+$/.test(pasteData)) {
          for (let i = 0; i < pinDigits.length && i < pasteData.length; i++) {
            pinDigits[i].value = pasteData[i];
          }
          updateFullPin();
        }
      });
    });
  }
});
