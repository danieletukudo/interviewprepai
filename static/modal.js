let activeModal = null;

function trapFocus(modal) {
  const focusable = modal.querySelectorAll(
    'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])',
  );
  const first = focusable[0];
  const last = focusable[focusable.length - 1];

  modal.addEventListener("keydown", (e) => {
    if (e.key !== "Tab") return;
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last?.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first?.focus();
    }
  });
}

export function openModal({ title, bodyHtml }) {
  closeModal();

  const overlay = document.createElement("div");
  overlay.className = "modal-overlay";
  overlay.setAttribute("role", "presentation");

  overlay.innerHTML = `
    <div class="modal-dialog" role="dialog" aria-modal="true" aria-labelledby="modal-title">
      <div class="modal-header">
        <h2 id="modal-title"></h2>
        <button type="button" class="modal-close" aria-label="Close">×</button>
      </div>
      <div class="modal-body"></div>
    </div>
  `;
  overlay.querySelector("#modal-title").textContent = title;
  overlay.querySelector(".modal-body").innerHTML = bodyHtml;

  const close = () => closeModal();
  overlay.querySelector(".modal-close").addEventListener("click", close);
  overlay.addEventListener("click", (e) => {
    if (e.target === overlay) close();
  });

  document.addEventListener("keydown", onEscape);
  function onEscape(e) {
    if (e.key === "Escape") {
      close();
      document.removeEventListener("keydown", onEscape);
    }
  }

  document.body.classList.add("modal-open");
  document.body.appendChild(overlay);
  activeModal = overlay;

  const dialog = overlay.querySelector(".modal-dialog");
  trapFocus(dialog);
  overlay.querySelector(".modal-close").focus();
}

export function closeModal() {
  if (activeModal) {
    activeModal.remove();
    activeModal = null;
  }
  document.body.classList.remove("modal-open");
}

export function buildQuestionListHtml(items) {
  if (!items?.length) {
    return '<p class="modal-empty">Nothing listed for this section.</p>';
  }
  const lis = items
    .map(
      (text, i) =>
        `<li><span class="q-index">${String(i + 1).padStart(2, "0")}</span><span>${escapeHtml(text)}</span></li>`,
    )
    .join("");
  return `<ol class="q-list modal-q-list">${lis}</ol>`;
}

export function buildTagsHtml(items) {
  if (!items?.length) {
    return '<p class="modal-empty">Nothing listed for this section.</p>';
  }
  const tags = items
    .map((t) => `<span class="tag">${escapeHtml(t)}</span>`)
    .join("");
  return `<div class="tag-list">${tags}</div>`;
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}
