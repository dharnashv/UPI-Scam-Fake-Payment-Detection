/**
 * UPI Scam Awareness Quiz & Educational Simulator
 */

let quizQuestions = [];
let userQuizAnswers = {};

async function initQuiz() {
  const container = document.getElementById('quiz-container');
  const resultsCard = document.getElementById('quiz-results-card');
  if (!container) return;

  resultsCard.style.display = 'none';
  container.style.display = 'block';
  container.innerHTML = '<p style="text-align: center; color: var(--text-muted);">Loading quiz simulator...</p>';
  userQuizAnswers = {};

  try {
    quizQuestions = await ApiService.getQuizQuestions();
    renderQuiz();
  } catch (err) {
    container.innerHTML = '<p style="text-align: center; color: var(--color-fraud);">Failed to load quiz.</p>';
  }
}

function renderQuiz() {
  const container = document.getElementById('quiz-container');
  container.innerHTML = '';

  quizQuestions.forEach((q, qIndex) => {
    const card = document.createElement('div');
    card.className = 'glass-panel quiz-card';

    let optionsHtml = '';
    q.options.forEach((opt, optIndex) => {
      optionsHtml += `
        <div class="quiz-option" id="q-${q.id}-opt-${optIndex}" onclick="selectQuizOption(${q.id}, ${optIndex})">
          <div style="width: 22px; height: 22px; border-radius: 50%; border: 1px solid var(--border-color); display: flex; align-items: center; justify-content: center; font-size: 0.75rem; font-weight: 700;">
            ${String.fromCharCode(65 + optIndex)}
          </div>
          <div style="font-size: 0.86rem; color: var(--text-primary);">${opt}</div>
        </div>
      `;
    });

    card.innerHTML = `
      <div style="display: flex; justify-content: space-between; margin-bottom: 0.75rem;">
        <span class="sample-badge badge-verified" style="font-size: 0.72rem;">Question ${qIndex + 1} of ${quizQuestions.length}</span>
      </div>
      <div style="background: rgba(0, 210, 255, 0.05); padding: 0.75rem 1rem; border-radius: var(--radius-sm); margin-bottom: 1rem; font-size: 0.85rem; color: var(--text-primary); border-left: 3px solid var(--accent-cyan);">
        <strong>Scenario:</strong> ${q.scenario}
      </div>
      <h4 style="font-size: 0.95rem; font-weight: 700; margin-bottom: 1rem;">${q.question}</h4>
      <div class="quiz-options-group">
        ${optionsHtml}
      </div>
      <div id="feedback-${q.id}" style="display: none; margin-top: 1rem; padding: 0.85rem; border-radius: var(--radius-sm); font-size: 0.82rem;"></div>
    `;

    container.appendChild(card);
  });

  const submitBtn = document.createElement('button');
  submitBtn.className = 'btn-primary';
  submitBtn.style.width = '100%';
  submitBtn.style.marginTop = '1rem';
  submitBtn.innerHTML = '<i class="fa-solid fa-check"></i> Evaluate Simulator Answers';
  submitBtn.onclick = submitQuizAnswers;
  container.appendChild(submitBtn);
}

function selectQuizOption(questionId, optionIndex) {
  userQuizAnswers[questionId] = optionIndex;
  CyberEffects.playBeep(520, 'sine', 0.05, 0.05);
  
  // Clear previous active classes for this question
  const totalOpts = 4;
  for (let i = 0; i < totalOpts; i++) {
    const el = document.getElementById(`q-${questionId}-opt-${i}`);
    if (el) el.classList.remove('selected');
  }
  
  const chosenEl = document.getElementById(`q-${questionId}-opt-${optionIndex}`);
  if (chosenEl) chosenEl.classList.add('selected');
}

async function submitQuizAnswers() {
  if (Object.keys(userQuizAnswers).length < quizQuestions.length) {
    showToast('Please answer all simulator questions before evaluating', 'warning');
    return;
  }

  try {
    showToast('Grading answers and compiling explanations...', 'info');
    const result = await ApiService.evaluateQuiz(userQuizAnswers);
    
    if (result.percentage >= 75) {
      CyberEffects.playVerifiedTone();
    } else {
      CyberEffects.playThreatAlarm();
    }

    // Highlight correct & incorrect
    result.feedback.forEach(fb => {
      const chosenEl = document.getElementById(`q-${fb.id}-opt-${fb.chosen_index}`);
      const correctEl = document.getElementById(`q-${fb.id}-opt-${fb.correct_index}`);
      const feedbackBox = document.getElementById(`feedback-${fb.id}`);

      if (chosenEl) {
        chosenEl.classList.add(fb.is_correct ? 'correct' : 'incorrect');
      }
      if (correctEl && !fb.is_correct) {
        correctEl.classList.add('correct');
      }

      if (feedbackBox) {
        feedbackBox.style.display = 'block';
        feedbackBox.style.background = fb.is_correct ? 'rgba(16, 185, 129, 0.12)' : 'rgba(239, 68, 68, 0.12)';
        feedbackBox.style.border = `1px solid ${fb.is_correct ? 'var(--color-verified)' : 'var(--color-fraud)'}`;
        feedbackBox.innerHTML = `
          <strong>${fb.is_correct ? '✅ Correct!' : '❌ Incorrect!'}</strong><br>
          ${fb.explanation}
        `;
      }
    });

    // Show results card at the top
    const resultsCard = document.getElementById('quiz-results-card');
    resultsCard.style.display = 'block';
    document.getElementById('quiz-rank-title').innerText = result.rank;
    document.getElementById('quiz-score-text').innerText = `You scored ${result.score} / ${result.total} (${result.percentage}%)`;
    resultsCard.scrollIntoView({ behavior: 'smooth' });

  } catch (err) {
    showToast(err.message || 'Error evaluating quiz', 'error');
  }
}
