(() => {
  'use strict';

  const isStandalone = () =>
    window.matchMedia('(display-mode: standalone)').matches ||
    window.navigator.standalone === true;

  const isIosSafari = () => {
    const ua = window.navigator.userAgent;
    const isIos = /iPad|iPhone|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    const isWebKit = /WebKit/.test(ua) && !/CriOS|FxiOS|EdgiOS/.test(ua);
    return isIos && isWebKit;
  };

  const showToastMessage = (text) => {
    const toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = text;
    toast.classList.add('show');
    window.setTimeout(() => toast.classList.remove('show'), 3200);
  };

  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('./sw.js', { scope: './' }).catch((err) => {
        console.warn('EneaCraft SW registration failed:', err);
      });
    });
  }

  let deferredPrompt = null;
  let installBtn = null;

  const ensureInstallButton = () => {
    if (installBtn || isStandalone()) return installBtn;
    const stack = document.querySelector('#start-screen .mc-btn-stack');
    if (!stack) return null;

    installBtn = document.createElement('button');
    installBtn.type = 'button';
    installBtn.id = 'btn-install-pwa';
    installBtn.className = 'mc-btn mc-btn-secondary';
    installBtn.textContent = '📲 Installa EneaCraft';
    installBtn.setAttribute('aria-label', 'Installa EneaCraft come applicazione sul dispositivo');
    stack.appendChild(installBtn);
    return installBtn;
  };

  window.addEventListener('beforeinstallprompt', (event) => {
    event.preventDefault();
    deferredPrompt = event;
    const btn = ensureInstallButton();
    if (!btn) return;

    btn.onclick = async () => {
      if (!deferredPrompt) return;
      btn.disabled = true;
      deferredPrompt.prompt();
      const { outcome } = await deferredPrompt.userChoice;
      deferredPrompt = null;
      if (outcome === 'accepted') {
        btn.remove();
        installBtn = null;
        showToastMessage('🎉 EneaCraft installata!');
      } else {
        btn.disabled = false;
      }
    };
  });

  window.addEventListener('appinstalled', () => {
    deferredPrompt = null;
    if (installBtn) {
      installBtn.remove();
      installBtn = null;
    }
    showToastMessage('🎉 EneaCraft pronta sulla schermata Home!');
  });

  window.addEventListener('DOMContentLoaded', () => {
    if (isIosSafari() && !isStandalone()) {
      const btn = ensureInstallButton();
      if (btn) {
        btn.textContent = '📲 Aggiungi a Home (iOS)';
        btn.onclick = () => {
          showToastMessage('Su Safari tocca Condividi e poi "Aggiungi alla schermata Home"');
        };
      }
    }
  });
})();
