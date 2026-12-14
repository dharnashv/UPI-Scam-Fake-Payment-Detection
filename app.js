/**
 * App Shell & Global State Management
 */

let authMode = 'login'; // 'login' or 'register'

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initAuthState();
  initDropzone();
  initQuiz();
  loadRecentReports();
});

// --- Tab Switching ---
function switchTab(tabId) {
  document.querySelectorAll('.nav-tab-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.tab === tabId);
  });

  document.querySelectorAll('.tab-content').forEach(section => {
    section.classList.toggle('active', section.id === `tab-${tabId}`);
  });

  if (tabId === 'history') {
    loadHistory();
  } else if (tabId === 'reports') {
    loadRecentReports();
  } else if (tabId === 'admin') {
    loadAdminDashboard();
  }
}

// --- Theme Toggling ---
function initTheme() {
  const savedTheme = localStorage.getItem('upishield_theme') || 'dark';
  document.documentElement.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme);
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme');
  const next = current === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('upishield_theme', next);
  updateThemeIcon(next);
}

function updateThemeIcon(theme) {
  const btn = document.getElementById('theme-toggle-btn');
  if (btn) {
    btn.innerHTML = theme === 'dark' ? '<i class="fa-solid fa-moon"></i>' : '<i class="fa-solid fa-sun"></i>';
  }
}

// --- Toast System ---
function showToast(message, type = 'info') {
  const container = document.getElementById('toast-container');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  
  let icon = 'fa-info-circle';
  if (type === 'success') icon = 'fa-check-circle';
  if (type === 'error') icon = 'fa-circle-exclamation';
  if (type === 'warning') icon = 'fa-triangle-exclamation';

  toast.innerHTML = `
    <i class="fa-solid ${icon}"></i>
    <span>${message}</span>
  `;

  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

// --- Modal Utilities ---
function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.add('active');
}

function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.remove('active');
}

// Close modal on click outside
window.addEventListener('click', (e) => {
  if (e.target.classList.contains('modal-overlay')) {
    e.target.classList.remove('active');
  }
});

// --- Auth State & Forms ---
function initAuthState() {
  const user = ApiService.getCurrentUser();
  const authContainer = document.getElementById('auth-buttons-container');
  if (!authContainer) return;

  if (user) {
    authContainer.innerHTML = `
      <div style="display: flex; align-items: center; gap: 0.6rem;">
        <span style="font-size: 0.85rem; font-weight: 600; color: var(--accent-cyan);"><i class="fa-solid fa-user-check"></i> ${user.username}</span>
        <button class="btn-secondary" style="padding: 0.35rem 0.75rem; font-size: 0.78rem;" onclick="logoutUser()">
          Logout
        </button>
      </div>
    `;
  } else {
    authContainer.innerHTML = `
      <button class="btn-secondary" onclick="openModal('auth-modal')">
        <i class="fa-solid fa-user-lock"></i> <span id="auth-btn-label">Login</span>
      </button>
    `;
  }
}

function toggleAuthMode() {
  authMode = authMode === 'login' ? 'register' : 'login';
  const title = document.getElementById('auth-modal-title');
  const submitBtn = document.getElementById('auth-submit-btn');
  const emailGroup = document.getElementById('auth-email-group');
  const switchPrompt = document.getElementById('auth-switch-prompt');
  const switchLink = document.getElementById('auth-switch-link');

  if (authMode === 'register') {
    title.innerText = 'Create UPIShield Account';
    submitBtn.innerText = 'Register';
    emailGroup.style.display = 'block';
    switchPrompt.innerText = 'Already have an account?';
    switchLink.innerText = 'Sign In';
  } else {
    title.innerText = 'Account Login';
    submitBtn.innerText = 'Sign In';
    emailGroup.style.display = 'none';
    switchPrompt.innerText = "Don't have an account?";
    switchLink.innerText = 'Create one';
  }
}

async function submitAuthForm(e) {
  e.preventDefault();
  const username = document.getElementById('auth-username').value.trim();
  const password = document.getElementById('auth-password').value;
  const email = document.getElementById('auth-email')?.value.trim();

  try {
    let res;
    if (authMode === 'login') {
      res = await ApiService.login({ username_or_email: username, password });
      showToast(`Welcome back, ${res.user.username}!`, 'success');
    } else {
      res = await ApiService.register({ username, email: email || `${username}@upi.local`, password });
      showToast('Registration successful! Logged in.', 'success');
    }

    ApiService.setToken(res.access_token);
    ApiService.setCurrentUser(res.user);
    closeModal('auth-modal');
    initAuthState();
  } catch (err) {
    showToast(err.message || 'Authentication failed', 'error');
  }
}

function logoutUser() {
  ApiService.setToken(null);
  ApiService.setCurrentUser(null);
  initAuthState();
  showToast('Logged out successfully', 'info');
}
