// KILAS_LAB Frontend Interactions & Lab Orchestration

async function toggleLab(labId, action, btnElement) {
  const originalText = btnElement.innerText;
  btnElement.innerText = action === 'start' ? 'Starting...' : 'Stopping...';
  btnElement.disabled = true;

  try {
    const res = await fetch(`/api/lab/${action}/${labId}`, { method: 'POST' });
    const data = await res.json();

    if (data.success) {
      window.location.reload();
    } else {
      alert(`Gagal: ${data.message || 'Terjadi kesalahan'}`);
      btnElement.innerText = originalText;
      btnElement.disabled = false;
    }
  } catch (err) {
    alert(`Error: ${err.message}`);
    btnElement.innerText = originalText;
    btnElement.disabled = false;
  }
}

async function unlockClue(labId) {
  const confirmUnlock = confirm(
    "💡 KONFIRMASI CLUE / HINT\n\n" +
    "Apakah Anda yakin ingin membuka Petunjuk (Clue)?\n" +
    "Kami menyarankan Anda mencoba teknik eksploitasi dan enumerasi secara mandiri terlebih dahulu untuk melatih insting bug bounty.\n\n" +
    "Tekan OK jika Anda membutuhkan arahan metodologi!"
  );

  if (!confirmUnlock) return;

  const btn = document.getElementById("btn-unlock-clue");
  if (btn) btn.disabled = true;

  try {
    const res = await fetch(`/api/lab/unlock-clue/${labId}`, { method: 'POST' });
    const data = await res.json();

    if (data.success) {
      const lockedBox = document.getElementById("clue-locked-box");
      const listContainer = document.getElementById("clue-list-container");
      if (lockedBox) lockedBox.style.display = "none";
      if (listContainer) {
        listContainer.innerHTML = "";
        data.clues.forEach((c, idx) => {
          const div = document.createElement("div");
          div.className = "clue-unlocked-card";
          div.innerHTML = `<span class="clue-number">Clue #${idx + 1}:</span> ${escapeHtml(c)}`;
          listContainer.appendChild(div);
        });
        listContainer.style.display = "block";
      }
    } else {
      alert(data.message || "Gagal membuka clue");
      if (btn) btn.disabled = false;
    }
  } catch (err) {
    alert(`Error: ${err.message}`);
    if (btn) btn.disabled = false;
  }
}

async function submitFlag(labId) {
  const input = document.getElementById("flag-input");
  const toast = document.getElementById("flag-toast");
  const btn = document.getElementById("btn-submit-flag");

  const flag = input ? input.value.trim() : "";
  if (!flag) {
    showToast(toast, "Harap masukkan flag terlebih dahulu!", "error");
    return;
  }

  btn.disabled = true;
  btn.innerText = "Memverifikasi...";

  try {
    const res = await fetch("/api/lab/submit-flag", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lab_id: labId, flag: flag })
    });
    const data = await res.json();

    if (data.success) {
      showToast(toast, `🎯 ${data.message}`, "success");
      btn.innerText = "SOLVED!";
      btn.classList.remove("btn-primary");
      btn.classList.add("btn-start");
      setTimeout(() => { window.location.reload(); }, 1600);
    } else {
      showToast(toast, `❌ ${data.message || 'Flag salah'}`, "error");
      btn.disabled = false;
      btn.innerText = "Submit Flag";
    }
  } catch (err) {
    showToast(toast, `Error koneksi: ${err.message}`, "error");
    btn.disabled = false;
    btn.innerText = "Submit Flag";
  }
}

function showToast(elem, msg, type) {
  if (!elem) return;
  elem.innerText = msg;
  elem.className = `toast ${type}`;
}

function escapeHtml(text) {
  const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' };
  return text.replace(/[&<>"']/g, m => map[m]);
}

function filterLabs(category, btnElement) {
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  btnElement.classList.add("active");

  const cards = document.querySelectorAll(".lab-card");
  cards.forEach(card => {
    const cardCat = card.getAttribute("data-category");
    const show = category === "all" || cardCat === category;
    if (show) {
      card.style.display = "flex";
      // Re-trigger entrance animation for a softer filter transition
      card.style.animation = "none";
      void card.offsetWidth;
      card.style.animation = "";
    } else {
      card.style.display = "none";
    }
  });
}

/* Soft glass: cursor-tracking spotlight on each lab card */
function initCardSpotlight() {
  document.querySelectorAll(".lab-card").forEach(card => {
    card.addEventListener("pointermove", (ev) => {
      const rect = card.getBoundingClientRect();
      card.style.setProperty("--mx", `${ev.clientX - rect.left}px`);
      card.style.setProperty("--my", `${ev.clientY - rect.top}px`);
    });
    card.addEventListener("pointerleave", () => {
      card.style.setProperty("--mx", "50%");
      card.style.setProperty("--my", "0%");
    });
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initCardSpotlight);
} else {
  initCardSpotlight();
}

