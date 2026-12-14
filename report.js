/**
 * Fraud Reporting & Community Intelligence Feed
 */

async function submitScamReport(e) {
  e.preventDefault();
  const vpa = document.getElementById('report-vpa').value.trim();
  const phone = document.getElementById('report-phone').value.trim();
  const category = document.getElementById('report-category').value;
  const amount = parseFloat(document.getElementById('report-amount').value || '0');
  const desc = document.getElementById('report-desc').value.trim();

  if (!vpa && !phone) {
    showToast('Please provide either a UPI ID or Phone number', 'error');
    return;
  }

  try {
    showToast('Submitting scam incident report...', 'info');
    await ApiService.submitReport({
      reported_vpa: vpa || null,
      reported_phone: phone || null,
      scam_type: category,
      scam_amount: amount,
      description: desc
    });

    showToast('Report submitted! Added to community threat blacklist.', 'success');
    document.getElementById('report-form').reset();
    loadRecentReports();
  } catch (err) {
    showToast(err.message || 'Error submitting report', 'error');
  }
}

async function loadRecentReports() {
  const container = document.getElementById('reports-feed-container');
  if (!container) return;

  try {
    const reports = await ApiService.getRecentReports();
    if (!reports || reports.length === 0) {
      container.innerHTML = '<p style="font-size: 0.82rem; color: var(--text-muted); text-align: center;">No reports submitted yet.</p>';
      return;
    }

    container.innerHTML = '';
    reports.forEach(r => {
      const card = document.createElement('div');
      card.className = 'glass-panel';
      card.style.padding = '0.9rem 1.1rem';
      card.style.background = 'var(--bg-secondary)';

      const dateStr = new Date(r.created_at).toLocaleDateString('en-IN', {
        day: 'numeric', month: 'short', year: 'numeric'
      });

      card.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.4rem;">
          <span class="sample-badge badge-fraud">${r.scam_type}</span>
          <span style="font-size: 0.74rem; color: var(--text-muted);">${dateStr}</span>
        </div>
        <div style="font-size: 0.88rem; font-weight: 700; color: var(--text-primary); margin-bottom: 0.25rem;">
          ${r.reported_vpa ? `<code>${r.reported_vpa}</code>` : ''} 
          ${r.reported_phone ? `<span style="color: var(--accent-cyan); margin-left: 0.4rem;"><i class="fa-solid fa-phone"></i> ${r.reported_phone}</span>` : ''}
        </div>
        <p style="font-size: 0.8rem; color: var(--text-secondary); margin-bottom: 0.4rem;">
          ${r.description}
        </p>
        <div style="display: flex; justify-content: space-between; font-size: 0.74rem; color: var(--text-muted);">
          <span>Reported Amount: <strong>₹${r.scam_amount.toLocaleString('en-IN')}</strong></span>
          <span>By: ${r.reporter_username || 'Citizen'}</span>
        </div>
      `;
      container.appendChild(card);
    });
  } catch (err) {
    console.error('Error loading reports feed:', err);
  }
}
