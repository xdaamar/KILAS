// Home page: category filter and background status sync.
(function () {
  const grid = document.getElementById('labsGrid');
  if (!grid) return;

  document.querySelectorAll('[data-filter]').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('[data-filter]')
        .forEach((b) => b.classList.toggle('active', b === btn));
      const filter = btn.dataset.filter;
      grid.querySelectorAll('[data-lab-card]').forEach((card) => {
        card.classList.toggle('is-hidden', filter !== 'all' && card.dataset.category !== filter);
      });
    });
  });

  async function syncStatus() {
    if (document.visibilityState !== 'visible') return;
    try {
      const res = await fetch('/api/platform/status');
      if (!res.ok) return;
      const data = await res.json();
      Object.entries(data.labs).forEach(([labId, status]) => {
        const card = grid.querySelector(`[data-lab-card="${labId}"]`);
        if (card) window.KILAS.renderCard(card, status);
      });
    } catch (_) {
      // Keep the server-rendered state; the next tick retries.
    }
  }

  function start() {
    syncStatus();
    setInterval(syncStatus, 15000);
  }

  if ('requestIdleCallback' in window) {
    requestIdleCallback(start, { timeout: 2000 });
  } else {
    setTimeout(start, 300);
  }
})();