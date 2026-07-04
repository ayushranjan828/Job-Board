// If the frontend is served from the same origin as the API (e.g. via
// `vercel dev`, or once deployed to Vercel), relative "/api" works as-is.
// If you're serving the frontend separately (e.g. `python -m http.server`)
// while the API runs on its own port, point this at that port instead.
const API_BASE =
  window.location.port === "8000" || window.location.pathname.startsWith("/api")
    ? "/api"
    : (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1") &&
      window.location.port !== "3000"
    ? "http://localhost:8000/api"
    : "/api";

const els = {
  rows: document.getElementById("job-rows"),
  empty: document.getElementById("empty-state"),
  search: document.getElementById("search"),
  location: document.getElementById("location"),
  jobType: document.getElementById("job-type"),
  remoteOnly: document.getElementById("remote-only"),
  jobCount: document.getElementById("job-count"),
  ticker: document.getElementById("ticker-text"),
  tickerRepeat: document.getElementById("ticker-text-repeat"),
  overlay: document.getElementById("overlay"),
  panel: document.getElementById("detail-panel"),
  panelContent: document.getElementById("detail-content"),
  closePanel: document.getElementById("close-panel"),
};

let allJobs = [];
let debounceTimer = null;

function statusClass(status) {
  if (status === "OPEN") return "status-open";
  if (status === "CLOSING SOON") return "status-closing";
  return "status-filled";
}

function formatSalary(job) {
  if (!job.salary_min && !job.salary_max) return "—";
  const fmt = (n) => `₹${(n / 100000).toFixed(1)}L`;
  if (job.salary_min && job.salary_max) {
    return `${fmt(job.salary_min)}–${fmt(job.salary_max)}`;
  }
  return fmt(job.salary_min || job.salary_max);
}

function formatDate(dateStr) {
  const d = new Date(dateStr);
  return d.toLocaleDateString("en-IN", { day: "2-digit", month: "short" });
}

function buildQuery() {
  const params = new URLSearchParams();
  if (els.search.value.trim()) params.set("search", els.search.value.trim());
  if (els.location.value.trim()) params.set("location", els.location.value.trim());
  if (els.jobType.value) params.set("job_type", els.jobType.value);
  if (els.remoteOnly.checked) params.set("remote_only", "true");
  return params.toString();
}

async function fetchJobs() {
  const query = buildQuery();
  const res = await fetch(`${API_BASE}/jobs${query ? `?${query}` : ""}`);
  if (!res.ok) throw new Error(`Failed to load jobs (${res.status})`);
  return res.json();
}

function renderRows(jobs) {
  els.rows.innerHTML = "";
  els.empty.classList.toggle("hidden", jobs.length > 0);
  els.jobCount.textContent = `${jobs.length} position${jobs.length === 1 ? "" : "s"}`;

  jobs.forEach((job, i) => {
    const row = document.createElement("div");
    row.className = "job-row flip-in border-board-divider";
    row.style.animationDelay = `${Math.min(i * 40, 400)}ms`;
    row.setAttribute("role", "button");
    row.setAttribute("tabindex", "0");

    row.innerHTML = `
      <span class="font-mono text-amber text-xs">${job.code}</span>
      <span class="font-medium">${job.title}</span>
      <span class="text-board-muted">${job.company}</span>
      <span class="text-board-muted">${job.location}${job.remote ? " · Remote" : ""}</span>
      <span class="font-mono text-xs text-board-muted">${job.job_type}</span>
      <span><span class="status-pill ${statusClass(job.status)}">${job.status}</span></span>
      <span class="font-mono text-xs text-board-muted sm:text-right">${formatDate(job.posted_date)}</span>
    `;

    row.addEventListener("click", () => openDetail(job));
    row.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") openDetail(job);
    });

    els.rows.appendChild(row);
  });
}

function openDetail(job) {
  els.panelContent.innerHTML = `
    <p class="font-mono text-xs text-amber mb-1">${job.code}</p>
    <h2 class="text-xl font-semibold mb-1">${job.title}</h2>
    <p class="text-board-muted mb-4">${job.company} · ${job.location}${job.remote ? " · Remote" : ""}</p>

    <div class="flex items-center gap-3 mb-4">
      <span class="status-pill ${statusClass(job.status)}">${job.status}</span>
      <span class="font-mono text-xs text-board-muted uppercase">${job.job_type}</span>
    </div>

    <p class="font-mono text-xs uppercase tracking-wider text-board-muted mb-1">Salary</p>
    <p class="mb-4">${formatSalary(job)}</p>

    <p class="font-mono text-xs uppercase tracking-wider text-board-muted mb-2">About the role</p>
    <p class="text-sm leading-relaxed mb-4">${job.description}</p>

    <div class="mb-6">
      ${job.tags.map((t) => `<span class="tag-chip">${t}</span>`).join("")}
    </div>

    ${
      job.apply_url
        ? `<a href="${job.apply_url}" target="_blank" rel="noopener"
             class="inline-block w-full text-center bg-amber text-board-bg font-mono text-sm uppercase tracking-wider py-2.5 rounded-sm hover:opacity-90 transition">
             Apply
           </a>`
        : ""
    }
  `;

  els.overlay.classList.remove("hidden");
  els.panel.classList.remove("translate-x-full");
}

function closeDetail() {
  els.overlay.classList.add("hidden");
  els.panel.classList.add("translate-x-full");
}

function updateTicker(jobs) {
  const open = jobs.filter((j) => j.status === "OPEN").length;
  const closing = jobs.filter((j) => j.status === "CLOSING SOON").length;
  const text = `${open} POSITIONS OPEN &nbsp;·&nbsp; ${closing} CLOSING SOON &nbsp;·&nbsp; UPDATED ${new Date().toLocaleDateString(
    "en-IN",
    { day: "2-digit", month: "short", year: "numeric" }
  ).toUpperCase()}`;
  els.ticker.innerHTML = text;
  els.tickerRepeat.innerHTML = text;
}

async function refresh() {
  try {
    const jobs = await fetchJobs();
    allJobs = jobs;
    renderRows(jobs);
    updateTicker(jobs);
  } catch (err) {
    els.rows.innerHTML = `<p class="text-rust font-mono text-sm p-4">Could not load jobs: ${err.message}</p>`;
  }
}

function debounceRefresh() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(refresh, 250);
}

els.search.addEventListener("input", debounceRefresh);
els.location.addEventListener("input", debounceRefresh);
els.jobType.addEventListener("change", refresh);
els.remoteOnly.addEventListener("change", refresh);
els.closePanel.addEventListener("click", closeDetail);
els.overlay.addEventListener("click", closeDetail);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeDetail();
});

refresh();
