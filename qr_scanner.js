/**
 * UPI QR Code Security Analyzer & Reverse-QR Trap Detector
 */

function setQrSample(type) {
  const input = document.getElementById('qr-payload-input');
  if (type === 'safe') {
    input.value = 'upi://pay?pa=store99@okhdfcbank&pn=Electronics%20Mart&am=1200.00&cu=INR&tn=Invoice%20492';
  } else {
    input.value = 'upi://pay?pa=sbi_kyc_refund@ybl&pn=SBI%20Refund%20Officer&am=15000.00&cu=INR&tn=Scan%20to%20Receive%20Refund';
  }
  analyzeQrPayload();
}

async function analyzeQrPayload() {
  const payload = document.getElementById('qr-payload-input').value.trim();
  if (!payload) {
    showToast('Please enter a UPI QR payload', 'error');
    return;
  }

  try {
    showToast('Analyzing QR security intent...', 'info');
    const result = await ApiService.analyzeQR(payload);
    renderQrResults(result);
  } catch (err) {
    showToast(err.message || 'Error analyzing QR code', 'error');
  }
}

function renderQrResults(data) {
  const container = document.getElementById('qr-analysis-result');
  container.style.display = 'block';

  const params = data.parsed_params || {};
  const isDanger = data.risk_level !== 'SAFE';

  if (isDanger) {
    CyberEffects.playThreatAlarm();
  } else {
    CyberEffects.playVerifiedTone();
  }

  let warningsHtml = '';
  (data.warning_messages || []).forEach(w => {
    warningsHtml += `<li style="margin-bottom: 0.4rem;">${w}</li>`;
  });

  container.innerHTML = `
    <div style="padding: 1.5rem; border-bottom: 1px solid var(--border-color); background: ${isDanger ? 'rgba(239, 68, 68, 0.12)' : 'rgba(16, 185, 129, 0.12)'};">
      <div style="display: flex; align-items: center; justify-content: space-between;">
        <div>
          <h3 style="font-size: 1.2rem; font-weight: 700; color: ${isDanger ? 'var(--color-fraud)' : 'var(--color-verified)'};">
            ${isDanger ? '🚨 HIGH RISK / DECEPTIVE QR DETECTED' : '✅ Standard Verified Payee QR'}
          </h3>
          <p style="font-size: 0.82rem; color: var(--text-secondary); margin-top: 0.2rem;">
            Intent: <strong>DEBIT FROM SCANNER'S ACCOUNT</strong>
          </p>
        </div>
        <div style="font-size: 2rem; color: ${isDanger ? 'var(--color-fraud)' : 'var(--color-verified)'};">
          <i class="fa-solid ${isDanger ? 'fa-triangle-exclamation' : 'fa-circle-check'}"></i>
        </div>
      </div>
    </div>

    <div style="padding: 1.25rem;">
      <table class="extracted-details-table" style="margin-bottom: 1rem;">
        <tr>
          <td>Payee VPA (Receiver)</td>
          <td>${params.payee_vpa || 'Not specified'}</td>
        </tr>
        <tr>
          <td>Payee Name</td>
          <td>${params.payee_name || 'Anonymous'}</td>
        </tr>
        <tr>
          <td>Pre-filled Amount</td>
          <td style="color: var(--accent-cyan);">${params.amount ? '₹ ' + params.amount.toLocaleString('en-IN') : 'User Enters Amount'}</td>
        </tr>
        <tr>
          <td>Transaction Note</td>
          <td>${params.transaction_note || 'None'}</td>
        </tr>
      </table>

      <div style="background: rgba(239, 68, 68, 0.08); border-left: 3px solid var(--color-fraud); padding: 0.85rem; border-radius: 0 var(--radius-sm) var(--radius-sm) 0; margin-bottom: 1rem;">
        <h4 style="font-size: 0.85rem; color: var(--color-fraud); font-weight: 700; margin-bottom: 0.3rem;">Forensic Security Advisory:</h4>
        <ul style="padding-left: 1.2rem; font-size: 0.82rem; color: var(--text-secondary);">
          ${warningsHtml}
        </ul>
      </div>

      <div style="background: rgba(0, 210, 255, 0.05); padding: 0.85rem; border-radius: var(--radius-sm); font-size: 0.82rem;">
        <strong>Recommended Action:</strong> ${data.advice}
      </div>
    </div>
  `;
}
