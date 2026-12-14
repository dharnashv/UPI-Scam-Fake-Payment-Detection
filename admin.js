/**
 * Admin Dashboard & Threat Intelligence Analytics
 */

let appChartInstance = null;
let scamChartInstance = null;

async function loadAdminDashboard() {
  try {
    const stats = await ApiService.getAdminStats();
    
    // Animated summary counters
    CyberEffects.animateCount('admin-stat-total', stats.total_scans, '', 800);
    CyberEffects.animateCount('admin-stat-fake', stats.fake_detected_count, '', 800);
    CyberEffects.animateCount('admin-stat-rate', stats.fraud_rate_percentage, '%', 800);
    CyberEffects.animateCount('admin-stat-blacklist', stats.total_blacklisted_vpas, '', 800);

    // Render Charts
    renderAppDistributionChart(stats.app_distribution);
    renderScamDistributionChart(stats.scam_type_distribution);

    // Load Blacklists Table
    loadAdminBlacklists();
  } catch (err) {
    showToast('Failed to load admin stats. Login as admin for full access.', 'warning');
  }
}

function renderAppDistributionChart(distData) {
  const ctx = document.getElementById('app-dist-chart')?.getContext('2d');
  if (!ctx) return;

  if (appChartInstance) {
    appChartInstance.destroy();
  }

  const labels = Object.keys(distData || {});
  const data = Object.values(distData || {});

  appChartInstance = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: labels,
      datasets: [{
        data: data,
        backgroundColor: ['#1a73e8', '#5f259f', '#00baf2', '#10b981'],
        borderWidth: 0
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'right',
          labels: { color: '#94a3b8', font: { family: 'Outfit', size: 11 } }
        }
      }
    }
  });
}

function renderScamDistributionChart(distData) {
  const ctx = document.getElementById('scam-dist-chart')?.getContext('2d');
  if (!ctx) return;

  if (scamChartInstance) {
    scamChartInstance.destroy();
  }

  const labels = Object.keys(distData || {});
  const data = Object.values(distData || {});

  scamChartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Detected Cases',
        data: data,
        backgroundColor: 'rgba(239, 68, 68, 0.75)',
        borderRadius: 4
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { ticks: { color: '#94a3b8', font: { family: 'Outfit', size: 10 } }, grid: { display: false } },
        y: { ticks: { color: '#94a3b8', font: { family: 'Outfit' } }, grid: { color: 'rgba(255,255,255,0.05)' } }
      },
      plugins: {
        legend: { display: false }
      }
    }
  });
}

async function loadAdminBlacklists() {
  const tbody = document.getElementById('admin-blacklist-table-body');
  if (!tbody) return;

  try {
    const list = await ApiService.getBlacklists();
    tbody.innerHTML = '';
    
    list.forEach(item => {
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><code>${item.vpa || 'N/A'}</code></td>
        <td>${item.phone || 'N/A'}</td>
        <td>${item.category}</td>
        <td><span class="sample-badge badge-fraud">${item.severity}</span></td>
        <td>${item.report_count} reports</td>
        <td>
          <button class="icon-btn" title="Remove" style="width: 28px; height: 28px; color: var(--color-fraud);" onclick="deleteBlacklistEntry(${item.id})">
            <i class="fa-solid fa-trash-can" style="font-size: 0.75rem;"></i>
          </button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; color: var(--text-muted);">Failed to load blacklists.</td></tr>';
  }
}

function openAddBlacklistModal() {
  openModal('add-blacklist-modal');
}

async function submitNewBlacklist(e) {
  e.preventDefault();
  const vpa = document.getElementById('bl-vpa').value.trim();
  const phone = document.getElementById('bl-phone').value.trim();
  const category = document.getElementById('bl-category').value;
  const severity = document.getElementById('bl-severity').value;
  const notes = document.getElementById('bl-notes').value.trim();

  try {
    await ApiService.addBlacklist({
      vpa: vpa || null,
      phone: phone || null,
      category,
      severity,
      notes
    });
    showToast('Threat identifier added to Blacklist', 'success');
    closeModal('add-blacklist-modal');
    document.getElementById('add-blacklist-form').reset();
    loadAdminBlacklists();
  } catch (err) {
    showToast(err.message || 'Error adding blacklist entry', 'error');
  }
}

async function deleteBlacklistEntry(id) {
  if (!confirm('Remove this identifier from the blacklist?')) return;
  try {
    await ApiService.deleteBlacklist(id);
    showToast('Entry removed', 'info');
    loadAdminBlacklists();
  } catch (err) {
    showToast('Error removing entry', 'error');
  }
}
