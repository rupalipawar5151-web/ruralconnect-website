/* =========================================================
   RURALCONNECT — CLIENT LOGIC (Django/DRF-connected version)

   This file keeps the exact same UI behaviour as before, but now
   talks to the real backend instead of using a local JS array:
     - Submitting a grievance -> POST /api/grievances/submit/
     - Tracking a grievance   -> GET  /api/grievances/track/
     - Dashboard data         -> GET  /api/grievances/
     - Dashboard aggregates   -> GET  /api/grievances/aggregate/
     - Resolving a grievance  -> POST /api/grievances/<ticket_id>/resolve/

   The dict (CATEGORY_MAP) and regex validation are kept here too,
   purely so the UI can render labels/colors instantly without
   waiting on a server round trip. The SERVER is the source of
   truth for what actually gets saved (see grievances/forms.py,
   grievances/utils.py, grievances/api_views.py).
   ========================================================= */

// ---------- category -> {department, basePriority} (for display only) ----------
const CATEGORY_MAP = {
  "Water Supply":           { dept: "Public Health Engineering Dept.", base: "High"   },
  "Electricity":             { dept: "State Electricity Board",          base: "High"   },
  "Health & Sanitation":     { dept: "District Health Dept.",            base: "High"   },
  "Roads & Infrastructure":  { dept: "Rural Development Dept.",          base: "Medium" },
  "Education":               { dept: "Education Dept.",                  base: "Medium" },
  "Land Dispute":            { dept: "Revenue Dept.",                    base: "Medium" },
  "Corruption":              { dept: "Vigilance Cell",                   base: "Medium" },
  "Other":                   { dept: "General Administration",           base: "Low"    },
};

// ---------- regex validation (checked client-side for instant feedback;
// the SAME rules are re-checked on the server in grievances/forms.py) ----------
function validateMobile(mobile){
  return /^[6-9]\d{9}$/.test(mobile.trim());
}
function validateVillage(name){
  return /^[A-Za-z][A-Za-z\s]{1,49}$/.test(name.trim());
}

// ---------- date formatting helpers ----------
function formatDate(isoString){
  if (!isoString) return '';
  const d = new Date(isoString);
  return d.toLocaleDateString('en-IN', { day:'2-digit', month:'short', year:'numeric' });
}
function daysBetween(iso1, iso2){
  if (!iso1 || !iso2) return null;
  const d1 = new Date(iso1), d2 = new Date(iso2);
  return Math.round((d2 - d1) / (1000*60*60*24));
}

// ---------- API base -----------
// Empty string because our API lives on the SAME Django server that
// serves this page (e.g. /api/grievances/), so no full domain is needed.
const API_BASE = '';

// ---------- toast (unchanged UI behaviour) ----------
function showToast(message){
  const c = document.getElementById('toast-container');
  const t = document.createElement('div');
  t.className = 'toast';
  t.textContent = message;
  c.appendChild(t);
  setTimeout(() => { t.style.opacity = '0'; t.style.transition='opacity .3s'; setTimeout(()=>t.remove(), 300); }, 3800);
}

function priorityPillClass(p){
  return p === 'High' ? 'pill-high' : p === 'Medium' ? 'pill-medium' : 'pill-low';
}

/* ================= UI WIRING ================= */

// tabs
const tabButtons = document.querySelectorAll('#tabs button');
function goTo(panel){
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.getElementById('panel-' + panel).classList.add('active');
  tabButtons.forEach(b => b.classList.toggle('active', b.dataset.panel === panel));
  if (panel === 'dashboard') renderDashboard();
  if (panel === 'home') renderHome();
  window.scrollTo({top:0, behavior:'smooth'});
}
tabButtons.forEach(b => b.addEventListener('click', () => goTo(b.dataset.panel)));
document.querySelectorAll('[data-goto]').forEach(b =>
  b.addEventListener('click', () => goTo(b.dataset.goto))
);

// populate category select + map table (built from the local
// CATEGORY_MAP just for instant rendering; the server has the same list)
const categorySelect = document.getElementById('in-category');
const mapTableBody = document.querySelector('#mapTable tbody');
Object.entries(CATEGORY_MAP).forEach(([cat, info]) => {
  const opt = document.createElement('option');
  opt.value = cat; opt.textContent = cat;
  categorySelect.appendChild(opt);

  const tr = document.createElement('tr');
  const pillClass = info.base === 'High' ? 'pill-high' : info.base === 'Medium' ? 'pill-medium' : 'pill-low';
  tr.innerHTML = `<td>${cat}</td><td>${info.dept}</td><td><span class="pill ${pillClass}">${info.base}</span></td>`;
  mapTableBody.appendChild(tr);
});

// dashboard category filter options
const filterCategory = document.getElementById('filterCategory');
Object.keys(CATEGORY_MAP).forEach(cat => {
  const opt = document.createElement('option');
  opt.value = cat; opt.textContent = cat;
  filterCategory.appendChild(opt);
});

// ---------- HOME: pull real numbers from the aggregate API ----------
async function renderHome(){
  try {
    const res = await fetch(`${API_BASE}/api/grievances/aggregate/`);
    const data = await res.json();
    const byStatus = data.by_status || {};
    const total = Object.values(byStatus).reduce((a,b) => a+b, 0);

    document.getElementById('statTotal').textContent = total;
    document.getElementById('statPending').textContent = byStatus.Pending || 0;
    document.getElementById('statResolved').textContent = byStatus.Resolved || 0;
  } catch (err) {
    console.error('Failed to load home stats:', err);
  }
}
renderHome();

// ---------- SUBMIT: POST to the API instead of building a local object ----------
const form = document.getElementById('grievanceForm');
function setInvalid(fieldId, invalid){
  document.getElementById(fieldId).classList.toggle('invalid', invalid);
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const name = document.getElementById('in-name').value.trim();
  const village = document.getElementById('in-village').value.trim();
  const mobile = document.getElementById('in-mobile').value.trim();
  const category = document.getElementById('in-category').value;
  const desc = document.getElementById('in-desc').value.trim();

  // Quick client-side check first, so the user gets instant feedback
  // without waiting on the network. The server re-validates everything
  // again with the exact same rules (see grievances/forms.py).
  let valid = true;
  setInvalid('f-name', name.length < 2); if (name.length < 2) valid = false;
  setInvalid('f-village', !validateVillage(village)); if (!validateVillage(village)) valid = false;
  setInvalid('f-mobile', !validateMobile(mobile)); if (!validateMobile(mobile)) valid = false;
  setInvalid('f-category', !category); if (!category) valid = false;
  setInvalid('f-desc', desc.length < 10); if (desc.length < 10) valid = false;

  if (!valid) return;

  try {
    const res = await fetch(`${API_BASE}/api/grievances/submit/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        full_name: name,
        village_name: village,
        mobile_number: mobile,
        category: category,
        description: desc,
      }),
    });

    const data = await res.json();

    if (!res.ok) {
      // The server rejected this (e.g. failed regex validation, missing category).
      // data.errors is a dict like { mobile_number: ["Enter a valid ..."] }
      const firstErrorField = Object.keys(data.errors || {})[0];
      const firstErrorMsg = firstErrorField ? data.errors[firstErrorField][0] : 'Submission failed.';
      showToast(firstErrorMsg);
      return;
    }

    // data is now the real, server-created grievance (with its real ticket_id,
    // department, priority, and submission_date — all decided by Django, not the browser)
    showToast(`Ticket ${data.ticket_id} received. We'll SMS ${mobile} on updates.`);
    renderResultTicket(data);
    renderHome();
    form.reset();

  } catch (err) {
    console.error('Submit failed:', err);
    showToast('Could not reach the server. Please try again.');
  }
});

function renderResultTicket(g){
  const area = document.getElementById('resultArea');
  area.innerHTML = `
    <div class="ticket" style="transform:rotate(1.5deg); max-width:340px;">
      <div class="stamp" style="border-color:var(--forest); color:var(--forest);">Filed</div>
      <div class="row"><span>Ticket ID</span><span class="mono id">${g.ticket_id}</span></div>
      <div class="perf"></div>
      <div class="row"><span>Village</span><span>${g.village_name}</span></div>
      <div class="row"><span>Category</span><span>${g.category}</span></div>
      <div class="row"><span>Department</span><span>${g.department}</span></div>
      <div class="row"><span>Priority</span><span class="pill ${priorityPillClass(g.priority)}">${g.priority}</span></div>
      <div class="row"><span>Filed on</span><span class="mono">${formatDate(g.submission_date)}</span></div>
    </div>
    <p style="font-size:12.5px; color:var(--ink-soft); margin-top:12px;">Save this Ticket ID — you'll need it to track your complaint.</p>
  `;
}

// ---------- TRACK: GET from the API instead of searching a local array ----------
document.getElementById('trackBtn').addEventListener('click', doTrack);
document.getElementById('trackInput').addEventListener('keydown', (e) => { if (e.key === 'Enter') doTrack(); });

async function doTrack(){
  const q = document.getElementById('trackInput').value.trim();
  const resultDiv = document.getElementById('trackResult');
  if (!q){ resultDiv.innerHTML = '<p class="empty-note">Enter a Ticket ID or mobile number to search.</p>'; return; }

  const paramName = /^RC-/i.test(q) ? 'ticket_id' : 'mobile';
  const url = `${API_BASE}/api/grievances/track/?${paramName}=${encodeURIComponent(q)}`;

  try {
    const res = await fetch(url);
    if (res.status === 404){
      resultDiv.innerHTML = '<p class="empty-note">No grievance found for that ID or mobile number.</p>';
      return;
    }
    const results = await res.json();
    if (!Array.isArray(results) || results.length === 0){
      resultDiv.innerHTML = '<p class="empty-note">No grievance found for that ID or mobile number.</p>';
      return;
    }
    resultDiv.innerHTML = results.map(g => statusCardHTML(g)).join('<hr class="rule">');
  } catch (err) {
    console.error('Track failed:', err);
    resultDiv.innerHTML = '<p class="empty-note">Could not reach the server. Please try again.</p>';
  }
}

function statusCardHTML(g){
  const steps = ["Filed","In Review","Assigned","Resolved"];
  const currentIndex = g.status === "Resolved" ? 3 : 1;
  const nodes = steps.map((s,i) => {
    let cls = '';
    if (i < currentIndex) cls = 'done';
    else if (i === currentIndex) cls = 'current';
    return `<div class="status-node ${cls}"><div class="dot"></div><div class="lbl">${s}</div></div>`;
  }).join('');

  const resolvedLine = g.resolution_date
    ? `<div style="font-size:13px; margin-top:4px;">Resolved: <span class="mono">${formatDate(g.resolution_date)}</span> · took ${daysBetween(g.submission_date, g.resolution_date)} day(s)</div>`
    : '';

  return `
  <div class="status-card">
    <div class="eyebrow">Ticket <span class="mono">${g.ticket_id}</span></div>
    <h3 style="margin:4px 0 2px;">${g.category}</h3>
    <p style="color:var(--ink-soft); font-size:13.5px; margin:0 0 6px;">${g.department}</p>
    <div class="row" style="display:flex; justify-content:space-between; font-size:13px; margin-top:10px;">
      <span>Filed: <span class="mono">${formatDate(g.submission_date)}</span></span>
      <span class="status-tag status-${g.status}">${g.status}</span>
    </div>
    ${resolvedLine}
    <div class="status-track">${nodes}</div>
  </div>`;
}

// ---------- DASHBOARD: GET all grievances + aggregates from the API ----------
document.getElementById('filterStatus').addEventListener('change', renderDashboard);
document.getElementById('filterCategory').addEventListener('change', renderDashboard);

async function renderDashboard(){
  const statusF = document.getElementById('filterStatus').value;
  const catF = document.getElementById('filterCategory').value;

  let list = [];
  let byCat = {};
  let byStatus = { Pending: 0, Resolved: 0 };

  try {
    const [listRes, aggRes] = await Promise.all([
      fetch(`${API_BASE}/api/grievances/`),
      fetch(`${API_BASE}/api/grievances/aggregate/`),
    ]);
    list = await listRes.json();
    const aggData = await aggRes.json();
    byCat = aggData.by_category || {};
    byStatus = aggData.by_status || { Pending: 0, Resolved: 0 };
  } catch (err) {
    console.error('Dashboard load failed:', err);
    document.getElementById('dashEmpty').textContent = 'Could not reach the server.';
    document.getElementById('dashEmpty').style.display = 'block';
    return;
  }

  // Sort newest first
  list.sort((a,b) => new Date(b.submission_date) - new Date(a.submission_date));

  if (statusF !== 'All') list = list.filter(g => g.status === statusF);
  if (catF !== 'All') list = list.filter(g => g.category === catF);

  // aggregate cards
  const aggRow = document.getElementById('aggRow');
  const pendingCard = `<div class="agg-card"><div class="k">Pending</div><div class="v">${byStatus.Pending || 0}</div></div>`;
  const resolvedCard = `<div class="agg-card"><div class="k">Resolved</div><div class="v">${byStatus.Resolved || 0}</div></div>`;
  aggRow.innerHTML = pendingCard + resolvedCard + Object.entries(byCat).map(([cat,n]) =>
    `<div class="agg-card"><div class="k">${cat}</div><div class="v">${n}</div></div>`).join('');

  const body = document.getElementById('dashBody');
  const empty = document.getElementById('dashEmpty');
  body.innerHTML = '';
  empty.style.display = list.length ? 'none' : 'block';
  empty.textContent = 'No grievances match this filter yet.';

  list.forEach(g => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td class="mono">${g.ticket_id}</td>
      <td>${g.village_name}</td>
      <td>${g.category}</td>
      <td>${g.department}</td>
      <td><span class="pill ${priorityPillClass(g.priority)}">${g.priority}</span></td>
      <td class="mono">${formatDate(g.submission_date)}</td>
      <td><span class="status-tag status-${g.status}">${g.status}</span></td>
      <td>${g.status === 'Pending'
        ? `<button class="resolve-btn" data-id="${g.ticket_id}">Mark Resolved</button>`
        : `<span style="font-size:11px; color:var(--ink-soft);">Resolved</span>`}</td>
    `;
    body.appendChild(tr);
  });

  body.querySelectorAll('.resolve-btn').forEach(btn => {
    btn.addEventListener('click', async () => {
      btn.disabled = true;
      btn.textContent = 'Resolving...';
      try {
        const res = await fetch(`${API_BASE}/api/grievances/${btn.dataset.id}/resolve/`, { method: 'POST' });
        if (!res.ok) throw new Error('Resolve failed');
        const updated = await res.json();
        showToast(`Ticket ${updated.ticket_id} marked Resolved.`);
        renderDashboard();
        renderHome();
      } catch (err) {
        console.error('Resolve failed:', err);
        showToast('Could not mark this ticket resolved. Please try again.');
        btn.disabled = false;
        btn.textContent = 'Mark Resolved';
      }
    });
  });
}
renderDashboard();