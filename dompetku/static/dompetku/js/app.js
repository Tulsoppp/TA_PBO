// DompetKu - Script Interaktivitas Lokal
document.addEventListener('DOMContentLoaded', () => {
    // 1. Mobile Sidebar Toggle
    const mobileToggle = document.getElementById('mobileMenuToggle');
    const sidebar = document.querySelector('.sidebar');
    const sidebarOverlay = document.getElementById('sidebarOverlay');

    if (mobileToggle && sidebar) {
        mobileToggle.addEventListener('click', () => {
            sidebar.classList.toggle('open');
            if (sidebarOverlay) {
                sidebarOverlay.classList.toggle('active');
            }
        });
    }

    if (sidebarOverlay) {
        sidebarOverlay.addEventListener('click', () => {
            sidebar.classList.remove('open');
            sidebarOverlay.classList.remove('active');
        });
    }

    // 2. PIN 4-digit auto tab & submit on login screen
    const pinDigits = document.querySelectorAll('.pin-digit');
    const fullPinInput = document.getElementById('fullPin');
    const pinForm = document.getElementById('pinForm');

    if (pinDigits.length > 0) {
        pinDigits[0].focus();

        pinDigits.forEach((input, idx) => {
            input.addEventListener('input', (e) => {
                const val = e.target.value;
                if (val.length >= 1) {
                    input.value = val.slice(-1);
                    if (idx < pinDigits.length - 1) {
                        pinDigits[idx + 1].focus();
                    }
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
                    if (pasteData.length >= 4 && pinForm) {
                        pinForm.submit();
                    }
                }
            });
        });

        function updateFullPin() {
            let combined = '';
            pinDigits.forEach(d => combined += d.value);
            if (fullPinInput) fullPinInput.value = combined;
            if (combined.length === 4 && pinForm) {
                pinForm.submit();
            }
        }
    }

    // 3. Modal Helper
    window.openModal = function(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) modal.classList.add('active');
    };

    window.closeModal = function(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) modal.classList.remove('active');
    };

    document.querySelectorAll('.modal-backdrop').forEach(backdrop => {
        backdrop.addEventListener('click', (e) => {
            if (e.target === backdrop) {
                backdrop.classList.remove('active');
            }
        });
    });

    // 4. Lonceng Notifikasi Dropdown
    const notifBellBtn = document.getElementById('notifBellBtn');
    const notifBellMobileBtn = document.getElementById('notifBellMobileBtn');
    const notifDropdown = document.getElementById('notifDropdown');

    function toggleNotifDropdown(e) {
        e.stopPropagation();
        if (notifDropdown) {
            const isVisible = notifDropdown.style.display === 'block';
            notifDropdown.style.display = isVisible ? 'none' : 'block';
        }
    }

    if (notifBellBtn) {
        notifBellBtn.addEventListener('click', toggleNotifDropdown);
    }
    if (notifBellMobileBtn) {
        notifBellMobileBtn.addEventListener('click', toggleNotifDropdown);
    }

    // Tutup dropdown notifikasi saat klik di luar
    document.addEventListener('click', (e) => {
        if (notifDropdown && notifDropdown.style.display === 'block') {
            if (!notifDropdown.contains(e.target) && e.target !== notifBellBtn && e.target !== notifBellMobileBtn) {
                notifDropdown.style.display = 'none';
            }
        }
    });
});

