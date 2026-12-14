/**
 * UPI ID & Phone Number Threat Lookup Engine
 */

async function performLookup() {
  const query = document.getElementById('lookup-query-input').value.trim();
  if (!query) {
    showToast('Please enter a UPI ID or Phone number', 'error');
    return;
  }

  try {
    showToast('Searching threat intelligence database...', 'info');
    const result = await ApiService.lookupIdentifier(query);
    renderLookupResult(result);
  } catch (err) {
    showToast(err.message || 'Lookup failed', 'error');
  }
}

function renderLookupResult(data) {
  const box = document.getElementById('lookup-result-box');
  box.style.display = 'block';

  let statusClass = 'badge-verified';
  let title = 'Clean Identifier';
  let icon = 'fa-circle-check';
  let iconColor = 'var(--color-verified)';

  if (data.risk_level === 'HIGH_RISK') {
    statusClass = 'badge-fraud';
    title = 'Blacklisted Scam Threat';
    icon = 'fa-triangle-exclamation';
    iconColor = 'var(--color-fraud)';
    CyberEffects.playThreatAlarm();
  } else if (data.risk_level === 'CAUTION') {
    statusClass = 'badge-fraud';
    title = 'Caution / Unverified Handle';
    icon = 'fa-circle-exclamation';
    iconColor = 'var(--color-suspicious)';
    CyberEffects.playThreatAlarm();
  } else {
    CyberEffects.playVerifiedTone();
  }

  let reasonsHtml = '';
  (data.reasons || []).forEach(r => {
    reasonsHtml += `<li style="margin-bottom: 0.35rem;">${r}</li>`;
  });

  box.innerHTML = `
    <div class="glass-panel" style="padding: 1.5rem; margin-top: 1rem;">
      <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border-color); padding-bottom: 1rem; margin-bottom: 1rem;">
        <div>
          <span class="sample-badge ${statusClass}">${data.risk_level}</span>
          <h3 style="font-size: 1.2rem; font-weight: 700; margin-top: 0.4rem;">
            <code>${data.query}</code>
          </h3>
          <p style="font-size: 0.82rem; color: var(--text-muted);">${title}</p>
        </div>
        <div style="font-size: 2.2rem; color: ${iconColor};">
          <i class="fa-solid ${icon}"></i>
        </div>
      </div>

      <div style="margin-bottom: 1rem;">
        <h4 style="font-size: 0.85rem; color: var(--text-muted); text-transform: uppercase; margin-bottom: 0.5rem;">Database Diagnostic Findings:</h4>
        <ul style="padding-left: 1.2rem; font-size: 0.84rem; color: var(--text-secondary);">
          ${reasonsHtml}
        </ul>
      </div>

      ${data.blacklist_details ? `
        <div style="background: rgba(239, 68, 68, 0.08); border: 1px solid rgba(239, 68, 68, 0.2); padding: 1rem; border-radius: var(--radius-sm);">
          <div style="font-size: 0.82rem; font-weight: 700; color: var(--color-fraud); margin-bottom: 0.3rem;">
            Blacklist Record Details:
          </div>
          <div style="font-size: 0.8rem; color: var(--text-secondary);">
            <strong>Category:</strong> ${data.blacklist_details.category}<br>
            <strong>Severity:</strong> ${data.blacklist_details.severity}<br>
            <strong>Added By:</strong> ${data.blacklist_details.added_by}<br>
            <strong>Notes:</strong> ${data.blacklist_details.notes || 'N/A'}
          </div>
        </div>
      ` : ''}
    </div>
  `;
}
