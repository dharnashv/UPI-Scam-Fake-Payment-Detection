/**
 * Scan History Table & Filter Manager
 */

async function loadHistory() {
  const tbody = document.getElementById('history-table-body');
  if (!tbody) return;

  const riskFilter = document.getElementById('history-filter-risk')?.value || '';
  const search = document.getElementById('history-search-input')?.value.trim() || '';

  try {
    tbody.innerHTML = '<tr><td colspan="7" style="text-align: center; color: var(--text-muted);">Loading scans...</td></tr>';
    const items = await ApiService.getHistory(riskFilter, search);

    if (!items || items.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7" style="text-align: center; color: var(--text-muted); padding: 2rem;">No scan records found.</td></tr>';
      return;
    }

    tbody.innerHTML = '';
    items.forEach(item => {
      const ext = item.extracted_data || {};
      const tr = document.createElement('tr');
      
      let badgeClass = 'badge-verified';
      if (item.risk_level === 'FAKE_FRAUD') badgeClass = 'badge-fraud';
      else if (item.risk_level === 'SUSPICIOUS') badgeClass = 'badge-fraud';

      const dateStr = new Date(item.created_at).toLocaleDateString('en-IN', {
        day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit'
      });

      tr.innerHTML = `
        <td style="font-family: var(--font-mono); font-weight: 600;">#${item.id}</td>
        <td>
          <div style="font-weight: 600;">${ext.app_detected || 'UPI'}</div>
          <div style="font-size: 0.74rem; color: var(--text-muted);">${ext.receiver_vpa || 'No VPA'}</div>
        </td>
        <td style="color: var(--accent-cyan); font-weight: 700;">
          ${ext.amount ? '₹' + ext.amount.toLocaleString('en-IN') : 'N/A'}
        </td>
        <td style="font-family: var(--font-mono); font-size: 0.8rem;">
          ${ext.utr_number || 'None'}
        </td>
        <td>
          <span class="sample-badge ${badgeClass}">${item.risk_level} (${Math.round(item.risk_score)}%)</span>
        </td>
        <td style="font-size: 0.76rem; color: var(--text-muted);">${dateStr}</td>
        <td>
          <button class="icon-btn" title="Delete Record" style="width: 28px; height: 28px; color: var(--color-fraud);" onclick="deleteHistory(${item.id})">
            <i class="fa-solid fa-trash-can" style="font-size: 0.75rem;"></i>
          </button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7" style="text-align: center; color: var(--color-fraud);">Failed to load history: ${err.message}</td></tr>`;
  }
}

async function deleteHistory(id) {
  if (!confirm('Are you sure you want to delete this scan record?')) return;
  try {
    await ApiService.deleteHistoryItem(id);
    showToast('Record deleted', 'info');
    loadHistory();
  } catch (err) {
    showToast('Error deleting record', 'error');
  }
}
