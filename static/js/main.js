// ── API Client ────────────────────────────────────────────────────────────────

const API_BASE = '/api';

function getToken() { return localStorage.getItem('access_token'); }
function getUser()  { return JSON.parse(localStorage.getItem('user') || 'null'); }

async function api(method, path, body = null, raw = false) {
  const headers = { 'Content-Type': 'application/json' };
  const token = getToken();
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const opts = { method, headers };
  if (body) opts.body = JSON.stringify(body);

  const resp = await fetch(API_BASE + path, opts);

  if (resp.status === 401) {
    // Try refresh
    const refreshed = await tryRefresh();
    if (!refreshed) { logout(); return null; }
    headers['Authorization'] = `Bearer ${getToken()}`;
    const retry = await fetch(API_BASE + path, { method, headers, body: opts.body });
    if (raw) return retry;
    return retry.ok ? retry.json() : null;
  }

  if (raw) return resp;
  if (resp.status === 204) return {};
  try { return await resp.json(); } catch { return null; }
}

async function tryRefresh() {
  const refresh = localStorage.getItem('refresh_token');
  if (!refresh) return false;
  const resp = await fetch(API_BASE + '/auth/token/refresh/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh })
  });
  if (!resp.ok) return false;
  const data = await resp.json();
  localStorage.setItem('access_token', data.access);
  return true;
}

async function login(email, password) {
  const resp = await fetch(API_BASE + '/auth/token/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });
  if (!resp.ok) return null;
  const data = await resp.json();
  localStorage.setItem('access_token', data.access);
  localStorage.setItem('refresh_token', data.refresh);
  // Fetch profile
  const profile = await api('GET', '/students/profile/');
  localStorage.setItem('user', JSON.stringify(profile));
  return profile;
}

function logout() {
  localStorage.clear();
  window.location.href = '/login/';
}

// ── Router / Auth Guard ───────────────────────────────────────────────────────

function requireAuth() {
  if (!getToken()) { window.location.href = '/login/'; return false; }
  return true;
}

function requireAdmin() {
  const user = getUser();
  if (!user || !user.is_staff) {
    toast('Access denied — admin only', 'error');
    return false;
  }
  return true;
}

// ── Toast ─────────────────────────────────────────────────────────────────────

function toast(msg, type = 'default', duration = 3000) {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.innerHTML = `<span>${msg}</span>`;
  container.appendChild(t);
  setTimeout(() => { t.style.opacity = '0'; t.style.transform = 'translateX(100%)'; t.style.transition = 'all .3s'; setTimeout(() => t.remove(), 300); }, duration);
}

// ── Modal helpers ─────────────────────────────────────────────────────────────

function openModal(id) {
  const m = document.getElementById(id);
  if (m) m.classList.add('open');
}

function closeModal(id) {
  const m = document.getElementById(id);
  if (m) m.classList.remove('open');
}

// Close modal on overlay click
document.addEventListener('click', e => {
  if (e.target.classList.contains('modal-overlay')) {
    e.target.classList.remove('open');
  }
});

// ── Status Badge helpers ──────────────────────────────────────────────────────

function statusBadge(status) {
  const map = {
    available: ['badge-green', 'Available'],
    full:      ['badge-red',   'Full'],
    maintenance: ['badge-amber', 'Maintenance'],
    active:    ['badge-green', 'Active'],
    vacated:   ['badge-gray',  'Vacated'],
    pending:   ['badge-amber', 'Pending'],
    paid:      ['badge-green', 'Paid'],
    overdue:   ['badge-red',   'Overdue'],
    submitted: ['badge-blue',  'Submitted'],
    assigned:  ['badge-blue',  'Assigned'],
    in_progress: ['badge-amber', 'In Progress'],
    resolved:  ['badge-green', 'Resolved'],
    closed:    ['badge-gray',  'Closed'],
  };
  const [cls, label] = map[status] || ['badge-gray', status];
  return `<span class="badge ${cls}">${label}</span>`;
}

function priorityBadge(p) {
  const map = { low: 'badge-gray', medium: 'badge-blue', high: 'badge-amber', urgent: 'badge-red' };
  return `<span class="badge ${map[p] || 'badge-gray'}">${p}</span>`;
}

// ── Sidebar active link ────────────────────────────────────────────────────────

function setActiveNav() {
  const path = window.location.pathname;
  document.querySelectorAll('.nav-item[data-path]').forEach(el => {
    el.classList.toggle('active', el.dataset.path === path);
  });
}


function applyRolePermissions() {
  const user = getUser();
  if (!user) return;

  const isAdmin = user.is_staff;
  
  // Hide elements marked as 'admin-only' if the user is a student
  document.querySelectorAll('.admin-only').forEach(el => {
    el.style.display = isAdmin ? '' : 'none';
  });

  // Hide elements marked as 'student-only' if the user is an admin
  document.querySelectorAll('.student-only').forEach(el => {
    el.style.display = isAdmin ? 'none' : '';
  });
}
// ── Populate sidebar user info ────────────────────────────────────────────────

function populateSidebar() {
  const user = getUser();
  if (!user) return;
  
  const avatar = document.getElementById('sidebar-avatar');
  const name = document.getElementById('sidebar-name');
  const role = document.getElementById('sidebar-role');
  
  if (avatar) avatar.textContent = (user.name || 'U').charAt(0).toUpperCase();
  if (name) name.textContent = user.name || user.email;
  if (role) role.textContent = user.is_staff ? 'Administrator' : 'Student';

  document.querySelectorAll('.admin-only').forEach(el => {
    el.style.display = user.is_staff ? '' : 'none';
  });

  document.querySelectorAll('.student-only').forEach(el => {
    el.style.display = user.is_staff ? 'none' : '';
  });
}

// ── Format date ───────────────────────────────────────────────────────────────

function fmtDate(d) {
  if (!d) return '—';
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}

// ── On page load ──────────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
  setActiveNav();
  populateSidebar();
});
