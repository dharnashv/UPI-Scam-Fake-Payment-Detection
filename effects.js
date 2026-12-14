/**
 * Cyber UI FX & Audio Synthesis Engine
 * Provides interactive particle matrix, 3D tilt cards, audio SFX, and HUD scan simulators.
 */

class CyberEffects {
  static soundEnabled = true;
  static audioCtx = null;

  static init() {
    this.initParticleCanvas();
    this.initTiltCards();
    this.initAudio();
  }

  // --- 1. Synthesized Web Audio FX (Zero External Sound Files Needed) ---
  static initAudio() {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (AudioContext) {
      // AudioContext starts on first user interaction to comply with browser autoplay policies
      const startAudio = () => {
        if (!this.audioCtx) {
          this.audioCtx = new AudioContext();
        }
        window.removeEventListener('click', startAudio);
      };
      window.addEventListener('click', startAudio);
    }
  }

  static toggleSound() {
    this.soundEnabled = !this.soundEnabled;
    const btn = document.getElementById('sound-toggle-btn');
    if (btn) {
      btn.innerHTML = this.soundEnabled ? '<i class="fa-solid fa-volume-high"></i>' : '<i class="fa-solid fa-volume-xmark"></i>';
      btn.title = this.soundEnabled ? 'Sound Effects Enabled' : 'Sound Effects Muted';
    }
    showToast(this.soundEnabled ? 'Sound FX Enabled' : 'Sound FX Muted', 'info');
  }

  static playBeep(freq = 440, type = 'sine', duration = 0.1, gainVal = 0.08) {
    if (!this.soundEnabled || !this.audioCtx) return;
    try {
      const osc = this.audioCtx.createOscillator();
      const gain = this.audioCtx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, this.audioCtx.currentTime);
      gain.gain.setValueAtTime(gainVal, this.audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, this.audioCtx.currentTime + duration);

      osc.connect(gain);
      gain.connect(this.audioCtx.destination);
      osc.start();
      osc.stop(this.audioCtx.currentTime + duration);
    } catch (e) {}
  }

  static playScanSweep() {
    if (!this.soundEnabled || !this.audioCtx) return;
    try {
      const osc = this.audioCtx.createOscillator();
      const gain = this.audioCtx.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(300, this.audioCtx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(1200, this.audioCtx.currentTime + 0.6);
      gain.gain.setValueAtTime(0.04, this.audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, this.audioCtx.currentTime + 0.6);

      osc.connect(gain);
      gain.connect(this.audioCtx.destination);
      osc.start();
      osc.stop(this.audioCtx.currentTime + 0.6);
    } catch (e) {}
  }

  static playVerifiedTone() {
    if (!this.soundEnabled) return;
    this.playBeep(523.25, 'triangle', 0.15); // C5
    setTimeout(() => this.playBeep(659.25, 'triangle', 0.15), 100); // E5
    setTimeout(() => this.playBeep(783.99, 'triangle', 0.35), 200); // G5
  }

  static playThreatAlarm() {
    if (!this.soundEnabled) return;
    this.playBeep(220, 'sawtooth', 0.2, 0.15);
    setTimeout(() => this.playBeep(180, 'sawtooth', 0.3, 0.18), 150);
  }

  // --- 2. Interactive Particle Matrix Canvas ---
  static initParticleCanvas() {
    const canvas = document.getElementById('cyber-bg-canvas');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    let width = canvas.width = window.innerWidth;
    let height = canvas.height = window.innerHeight;

    window.addEventListener('resize', () => {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    });

    const particles = [];
    const count = Math.min(50, Math.floor(width / 30));

    for (let i = 0; i < count; i++) {
      particles.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.6,
        vy: (Math.random() - 0.5) * 0.6,
        radius: Math.random() * 2 + 1,
        alpha: Math.random() * 0.5 + 0.2
      });
    }

    let mouseX = -1000, mouseY = -1000;
    window.addEventListener('mousemove', (e) => {
      mouseX = e.clientX;
      mouseY = e.clientY;
    });

    function draw() {
      ctx.clearRect(0, 0, width, height);

      // Check current theme
      const isDark = document.documentElement.getAttribute('data-theme') !== 'light';
      const nodeColor = isDark ? '0, 210, 255' : '0, 120, 240';

      for (let i = 0; i < particles.length; i++) {
        const p = particles[i];
        p.x += p.vx;
        p.y += p.vy;

        if (p.x < 0 || p.x > width) p.vx *= -1;
        if (p.y < 0 || p.y > height) p.vy *= -1;

        // Draw node
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${nodeColor}, ${p.alpha})`;
        ctx.fill();

        // Connect with nearby particles
        for (let j = i + 1; j < particles.length; j++) {
          const p2 = particles[j];
          const dist = Math.hypot(p.x - p2.x, p.y - p2.y);
          if (dist < 130) {
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.strokeStyle = `rgba(${nodeColor}, ${(1 - dist / 130) * 0.15})`;
            ctx.lineWidth = 0.8;
            ctx.stroke();
          }
        }

        // Connect with mouse cursor
        const mouseDist = Math.hypot(p.x - mouseX, p.y - mouseY);
        if (mouseDist < 160) {
          ctx.beginPath();
          ctx.moveTo(p.x, p.y);
          ctx.lineTo(mouseX, mouseY);
          ctx.strokeStyle = `rgba(99, 102, 241, ${(1 - mouseDist / 160) * 0.35})`;
          ctx.lineWidth = 1.2;
          ctx.stroke();
        }
      }
      requestAnimationFrame(draw);
    }
    draw();
  }

  // --- 3. 3D Perspective Tilt Physics for Cards ---
  static initTiltCards() {
    document.querySelectorAll('.tilt-card').forEach(card => {
      card.addEventListener('mousemove', (e) => {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        const centerX = rect.width / 2;
        const centerY = rect.height / 2;

        const rotateX = ((y - centerY) / centerY) * -7;
        const rotateY = ((x - centerX) / centerX) * 7;

        card.style.transform = `perspective(800px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-3px)`;
      });

      card.addEventListener('mouseleave', () => {
        card.style.transform = 'perspective(800px) rotateX(0deg) rotateY(0deg) translateY(0)';
      });
    });
  }

  // --- 4. Smooth Count-Up Number Animator ---
  static animateCount(elementId, targetValue, suffix = '%', duration = 800) {
    const el = document.getElementById(elementId);
    if (!el) return;

    let start = 0;
    const startTime = performance.now();

    function update(now) {
      const elapsed = now - startTime;
      const progress = Math.min(elapsed / duration, 1);
      // Ease out cubic
      const eased = 1 - Math.pow(1 - progress, 3);
      const current = Math.round(start + (targetValue - start) * eased);

      el.innerText = `${current}${suffix}`;
      if (progress < 1) {
        requestAnimationFrame(update);
      }
    }
    requestAnimationFrame(update);
  }

  // --- 5. Forensic Scan Progress Simulator ---
  static async simulateScanProgress(onComplete) {
    const dropzone = document.getElementById('upload-dropzone');
    const fill = document.getElementById('forensic-progress-fill');
    const log = document.getElementById('scan-terminal-log');

    if (!dropzone || !fill || !log) {
      if (onComplete) onComplete();
      return;
    }

    dropzone.classList.add('is-scanning');
    this.playScanSweep();

    const steps = [
      { pct: 25, text: '⚡ [1/4] Matrix Image Preprocessing & Contrast Calibration...' },
      { pct: 55, text: '🔍 [2/4] Executing OCR Character & EXIF Tamper Extraction...' },
      { pct: 80, text: '⚖️ [3/4] Validating 12-digit UTR, NPCI Handles & Blacklist...' },
      { pct: 100, text: '🤖 [4/4] Random Forest ML Classifier Inference Complete!' }
    ];

    for (let i = 0; i < steps.length; i++) {
      fill.style.width = `${steps[i].pct}%`;
      log.innerText = steps[i].text;
      this.playBeep(440 + i * 110, 'sine', 0.05);
      await new Promise(r => setTimeout(r, 220));
    }

    dropzone.classList.remove('is-scanning');
    if (onComplete) onComplete();
  }
}

// Auto-initialize on load
document.addEventListener('DOMContentLoaded', () => {
  CyberEffects.init();
});
