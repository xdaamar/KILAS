// Shared lab controls. Page-specific behaviour lives in home.js / detail.js.
(function () {
  const LABEL = { start: '▶ Start Lab', stop: '■ Stop Lab' };

  function setBusy(btn, busy) {
    if (!btn.dataset.label) btn.dataset.label = btn.textContent.trim();
    btn.disabled = busy;
    btn.textContent = busy
      ? (btn.dataset.action === 'start' ? 'Starting...' : 'Stopping...')
      : btn.dataset.label;
  }

  function renderCard(card, status) {
    const running = Boolean(status && status.running);
    const dot = card.querySelector('[data-role="dot"]');
    const text = card.querySelector('[data-role="status"]');
    const link = card.querySelector('[data-role="target"]');
    const btn = card.querySelector('[data-action="start"], [data-action="stop"]');

    if (dot) dot.classList.toggle('active', running);
    if (text) text.textContent = running ? `Target Aktif · Port ${status.port}` : 'Lab Offline';
    if (link) {
      link.hidden = !running;
      if (running && status.target_url) link.href = status.target_url;
    }
    if (btn) {
      const action = running ? 'stop' : 'start';
      btn.dataset.action = action;
      delete btn.dataset.label;
      btn.disabled = false;
      btn.classList.toggle('btn-stop', running);
      btn.classList.toggle('btn-start', !running);
      btn.textContent = LABEL[action];
    }
  }

  async function toggleLab(btn) {
    const card = btn.closest('[data-lab-card]');
    const { lab, action } = btn.dataset;
    setBusy(btn, true);
    try {
      const res = await fetch(`/api/lab/${action}/${lab}`, { method: 'POST' });
      const data = await res.json();
      if (!data.success) throw new Error(data.message || 'Perintah lab gagal');
      if (card) renderCard(card, data.status);
      else window.location.reload();
    } catch (err) {
      window.alert(err.message);
      setBusy(btn, false);
    }
  }

  document.addEventListener('click', (ev) => {
    const btn = ev.target.closest('[data-action="start"], [data-action="stop"]');
    if (btn) toggleLab(btn);
  });

  window.KILAS = { renderCard };
})();