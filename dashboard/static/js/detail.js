// Lab detail page: clue reveal and flag submission.
(function () {
  const form = document.querySelector('.flag-form');
  const labId = form ? form.dataset.lab : null;

  function showToast(elem, msg, type) {
    if (!elem) return;
    elem.textContent = msg;
    elem.className = `toast ${type}`;
  }

  function escapeHtml(text) {
    const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' };
    return text.replace(/[&<>"']/g, (m) => map[m]);
  }

  const clueBtn = document.getElementById('btn-unlock-clue');
  if (clueBtn) {
    clueBtn.addEventListener('click', async () => {
      const proceed = window.confirm(
        'KONFIRMASI CLUE / HINT\n\n' +
        'Apakah Anda yakin ingin membuka Petunjuk (Clue)?\n' +
        'Kami menyarankan Anda mencoba teknik eksploitasi dan enumerasi secara mandiri terlebih dahulu.\n\n' +
        'Tekan OK jika Anda membutuhkan arahan metodologi.'
      );
      if (!proceed) return;

      clueBtn.disabled = true;
      try {
        const res = await fetch(`/api/lab/unlock-clue/${clueBtn.dataset.lab}`, { method: 'POST' });
        const data = await res.json();
        if (!data.success) throw new Error(data.message || 'Gagal membuka clue');

        document.getElementById('clue-locked-box')?.remove();
        const list = document.getElementById('clue-list-container');
        list.hidden = false;
        list.innerHTML = '';
        data.clues.forEach((clue, idx) => {
          const div = document.createElement('div');
          div.className = 'clue-unlocked-card';
          div.innerHTML = `<span class="clue-number">Clue #${idx + 1}:</span> ${escapeHtml(clue)}`;
          list.appendChild(div);
        });
      } catch (err) {
        window.alert(err.message);
        clueBtn.disabled = false;
      }
    });
  }

  const submitBtn = document.getElementById('btn-submit-flag');
  if (submitBtn && labId) {
    submitBtn.addEventListener('click', async () => {
      const input = document.getElementById('flag-input');
      const toast = document.getElementById('flag-toast');
      const flag = input ? input.value.trim() : '';
      if (!flag) {
        showToast(toast, 'Harap masukkan flag terlebih dahulu.', 'error');
        return;
      }

      submitBtn.disabled = true;
      submitBtn.textContent = 'Memverifikasi...';
      try {
        const res = await fetch('/api/lab/submit-flag', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ lab_id: labId, flag })
        });
        const data = await res.json();
        if (!data.success) throw new Error(data.message || 'Flag salah');

        showToast(toast, `🎯 ${data.message}`, 'success');
        submitBtn.textContent = 'SOLVED!';
        submitBtn.classList.remove('btn-primary');
        submitBtn.classList.add('btn-start');
        setTimeout(() => window.location.reload(), 1600);
      } catch (err) {
        showToast(toast, `❌ ${err.message}`, 'error');
        submitBtn.disabled = false;
        submitBtn.textContent = 'Submit Flag';
      }
    });
  }
})();