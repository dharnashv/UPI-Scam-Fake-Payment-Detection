/**
 * OCR Screenshot Scanner & Forensic Diagnostics with Enhanced VFX & Audio
 */

let lastScanResult = null;

function initDropzone() {
  const dropzone = document.getElementById('upload-dropzone');
  const fileInput = document.getElementById('screenshot-file-input');

  if (!dropzone || !fileInput) return;

  ['dragenter', 'dragover'].forEach(eventName => {
    dropzone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropzone.classList.add('dragover');
    });
  });

  ['dragleave', 'drop'].forEach(eventName => {
    dropzone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropzone.classList.remove('dragover');
    });
  });

  dropzone.addEventListener('drop', (e) => {
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFileUpload(files[0]);
    }
  });

  fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
      handleFileUpload(e.target.files[0]);
    }
  });
}

async function handleFileUpload(file) {
  const formData = new FormData();
  formData.append('file', file);

  try {
    showToast('Analyzing image matrix & forensic OCR signatures...', 'info');
    
    // Run VFX progress & API in parallel
    const [result] = await Promise.all([
      ApiService.uploadScreenshot(formData),
      new Promise(resolve => CyberEffects.simulateScanProgress(resolve))
    ]);

    renderScanResults(result);
    showToast('Analysis complete!', 'success');
  } catch (err) {
    showToast(err.message || 'Error scanning screenshot', 'error');
  }
}

async function scanSample(sampleId) {
  const formData = new FormData();
  formData.append('sample_id', sampleId);

  try {
    showToast('Loading preset screenshot & initializing forensic rules...', 'info');
    
    const [result] = await Promise.all([
      ApiService.uploadScreenshot(formData),
      new Promise(resolve => CyberEffects.simulateScanProgress(resolve))
    ]);

    renderScanResults(result);
    showToast('Sample analysis completed!', 'success');
  } catch (err) {
    showToast(err.message || 'Error analyzing sample', 'error');
  }
}

async function submitManualAnalysis(e) {
  e.preventDefault();
  const amount = parseFloat(document.getElementById('manual-amount').value);
  const vpa = document.getElementById('manual-vpa').value.trim();
  const utr = document.getElementById('manual-utr').value.trim();

  try {
    showToast('Executing multi-factor forensic engine...', 'info');
    const result = await ApiService.manualAnalyze({
      amount: amount,
      receiver_vpa: vpa,
      utr_number: utr,
      receiver_name: 'Manual Recipient'
    });
    renderScanResults(result);
    showToast('Manual parameter check complete!', 'success');
  } catch (err) {
    showToast(err.message || 'Error analyzing parameters', 'error');
  }
}

function renderScanResults(data) {
  lastScanResult = data;
  document.getElementById('scanner-placeholder').style.display = 'none';
  const resultsCard = document.getElementById('scanner-results-card');
  resultsCard.style.display = 'block';

  // Apply glowing border effect based on risk level
  resultsCard.classList.remove('glow-verified', 'glow-suspicious', 'glow-fraud');
  if (data.risk_level === 'VERIFIED') {
    resultsCard.classList.add('glow-verified');
    CyberEffects.playVerifiedTone();
  } else if (data.risk_level === 'SUSPICIOUS') {
    resultsCard.classList.add('glow-suspicious');
    CyberEffects.playThreatAlarm();
  } else {
    resultsCard.classList.add('glow-fraud');
    CyberEffects.playThreatAlarm();
  }

  // 1. Verdict Header
  const header = document.getElementById('result-verdict-header');
  header.className = `verdict-header verdict-${data.risk_level}`;
  
  document.getElementById('result-verdict-title').innerText = data.verdict_title;
  document.getElementById('result-verdict-summary').innerText = data.verdict_summary;

  const badgeIcon = document.getElementById('result-verdict-badge');
  if (data.risk_level === 'VERIFIED') {
    badgeIcon.innerHTML = '<i class="fa-solid fa-circle-check" style="color: var(--color-verified);"></i>';
  } else if (data.risk_level === 'SUSPICIOUS') {
    badgeIcon.innerHTML = '<i class="fa-solid fa-triangle-exclamation" style="color: var(--color-suspicious);"></i>';
  } else {
    badgeIcon.innerHTML = '<i class="fa-solid fa-skull-crossbones pulse-fraud" style="color: var(--color-fraud);"></i>';
  }

  // 2. Risk Score & Animated Gauge
  const score = Math.round(data.risk_score);
  CyberEffects.animateCount('risk-score-value', score, '%', 900);
  
  const circle = document.getElementById('risk-gauge-circle');
  const circumference = 2 * Math.PI * 32; // ~201
  const offset = circumference - (score / 100) * circumference;
  circle.style.strokeDashoffset = offset;

  if (score >= 60) {
    circle.style.stroke = 'var(--color-fraud)';
  } else if (score >= 30) {
    circle.style.stroke = 'var(--color-suspicious)';
  } else {
    circle.style.stroke = 'var(--color-verified)';
  }

  const mlProb = data.ml_prediction?.ml_fraud_probability || score;
  document.getElementById('ml-prob-text').innerText = `ML Risk Probability: ${mlProb}% | Classifier: Random Forest`;

  // 3. Extracted Details
  const ext = data.extracted_data || {};
  document.getElementById('res-app').innerText = ext.app_detected || 'UPI Standard';
  
  const amtFormatted = ext.amount ? `₹ ${parseFloat(ext.amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}` : 'Not Detected';
  document.getElementById('res-amount').innerText = amtFormatted;
  document.getElementById('res-vpa').innerText = ext.receiver_vpa || 'Not Detected';
  document.getElementById('res-name').innerText = ext.receiver_name || 'Payee';
  document.getElementById('res-utr').innerText = ext.utr_number || 'Missing / Not Found';
  
  const statusEl = document.getElementById('res-status');
  const st = (ext.payment_status || 'SUCCESS').toUpperCase();
  statusEl.innerHTML = `<span class="sample-badge ${st === 'SUCCESS' ? 'badge-verified' : 'badge-fraud'}">${st}</span>`;
  
  document.getElementById('res-date').innerText = ext.transaction_date || 'Current Date';

  // 4. Triggered Rules
  const rulesContainer = document.getElementById('rules-container');
  rulesContainer.innerHTML = '';
  
  if (data.rules_triggered && data.rules_triggered.length > 0) {
    data.rules_triggered.forEach(rule => {
      const card = document.createElement('div');
      card.className = `rule-item-card severity-${rule.severity} tilt-card`;
      card.innerHTML = `
        <div class="rule-title">
          <span>${rule.title}</span>
          <span style="font-size: 0.72rem; opacity: 0.85;">${rule.severity}</span>
        </div>
        <div class="rule-desc">${rule.description}</div>
      `;
      rulesContainer.appendChild(card);
    });
    CyberEffects.initTiltCards();
  } else {
    rulesContainer.innerHTML = `
      <div style="font-size: 0.82rem; color: var(--color-verified); padding: 0.5rem 0;">
        <i class="fa-solid fa-check-double"></i> All 15+ forensic checks passed cleanly.
      </div>
    `;
  }

  // 5. Tailored Safety Guidelines
  const guideList = document.getElementById('guidance-list');
  guideList.innerHTML = '';
  (data.safety_guidelines || []).forEach(step => {
    const li = document.createElement('li');
    li.innerText = step;
    guideList.appendChild(li);
  });

  // Smooth scroll into results view
  resultsCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function reportCurrentScan() {
  if (!lastScanResult) return;
  const ext = lastScanResult.extracted_data || {};
  switchTab('reports');
  if (ext.receiver_vpa) {
    document.getElementById('report-vpa').value = ext.receiver_vpa;
  }
  if (ext.amount) {
    document.getElementById('report-amount').value = ext.amount;
  }
  document.getElementById('report-desc').value = `Auto-populated from Scan #${lastScanResult.scan_id}. Triggered rule: ${lastScanResult.verdict_title}`;
}
