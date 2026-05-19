'use strict';

const API = 'http://localhost:8000';

// ── Utility ──────────────────────────────────────────
function gradeColor(grade) {
  const map = { 'A+': '#c8f060', 'A': '#a0e040', 'B': '#60d0a0', 'C': '#60c8f0', 'D': '#f0c060', 'F': '#f06060' };
  return map[grade] || '#7a7a90';
}

function scoreToColor(score) {
  if (score >= 75) return '#c8f060';
  if (score >= 55) return '#60d0a0';
  if (score >= 35) return '#f0c060';
  return '#f06060';
}

function escHtml(str) {
  return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

// ── Tabs ─────────────────────────────────────────────
document.querySelectorAll('.tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    tab.classList.add('active');
    document.getElementById('panel-' + tab.dataset.tab).classList.add('active');
  });
});

// ── Toggle visibility ────────────────────────────────
const pwInput = document.getElementById('pw-input');
document.getElementById('toggle-vis').addEventListener('click', () => {
  pwInput.type = pwInput.type === 'password' ? 'text' : 'password';
});

// ── Analyze ──────────────────────────────────────────
const analyzeResult = document.getElementById('analyze-result');

function renderResult(data) {
  const color = scoreToColor(data.score);
  const issueHtml = data.issues.length ? `
    <div class="issues-section">
      <p class="section-heading">Issues found</p>
      <div class="issue-list">
        ${data.issues.map(i => `
          <div class="issue-item ${escHtml(i.severity)}">
            <span class="issue-dot"></span>
            <span>${escHtml(i.message)}</span>
          </div>`).join('')}
      </div>
    </div>` : '';

  const suggestHtml = data.suggestions.length ? `
    <div class="suggestions-section">
      <p class="section-heading">Suggestions</p>
      <div class="suggestion-list">
        ${data.suggestions.map(s => `<p class="suggestion-item">${escHtml(s)}</p>`).join('')}
      </div>
    </div>` : '';

  analyzeResult.innerHTML = `
    <div class="meter-section">
      <div class="meter-row">
        <span class="meter-label">Strength</span>
        <span class="meter-grade" style="color:${escHtml(gradeColor(data.grade))}">${escHtml(data.grade)}</span>
      </div>
      <div class="meter-track">
        <div class="meter-fill" style="width:${data.score}%;background:${color}"></div>
      </div>
    </div>

    <div class="stats-grid">
      <div class="stat-box">
        <p class="stat-label">Entropy</p>
        <p class="stat-value">${data.entropy_bits} <span style="font-size:11px;color:var(--subtle)">bits</span></p>
      </div>
      <div class="stat-box">
        <p class="stat-label">Charset</p>
        <p class="stat-value">${data.charset_size} <span style="font-size:11px;color:var(--subtle)">chars</span></p>
      </div>
      <div class="stat-box">
        <p class="stat-label">Crack time</p>
        <p class="stat-value" style="font-size:12px;line-height:1.4;padding-top:3px">${escHtml(data.crack_time_display)}</p>
      </div>
    </div>

    ${issueHtml}
    ${suggestHtml}
  `;
}

async function analyze() {
  const pw = pwInput.value;
  if (!pw) return;

  analyzeResult.innerHTML = `<div class="empty-state"><span class="spinner"></span>Analyzing…</div>`;

  try {
    const res = await fetch(`${API}/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ password: pw }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Server error ${res.status}`);
    }

    renderResult(await res.json());
  } catch (e) {
    analyzeResult.innerHTML = `
      <div class="empty-state" style="color:var(--err)">
        <div class="empty-icon">⚠</div>
        ${escHtml(e.message)}
      </div>`;
  }
}

document.getElementById('analyze-btn').addEventListener('click', analyze);
pwInput.addEventListener('keydown', e => { if (e.key === 'Enter') analyze(); });

// ── Generator ────────────────────────────────────────
const lenSlider  = document.getElementById('gen-length');
const lenDisplay = document.getElementById('len-display');
lenSlider.addEventListener('input', () => { lenDisplay.textContent = lenSlider.value; });

function toggleOpt(id) {
  const el  = document.getElementById(id);
  const cb  = el.querySelector('input');
  const ind = el.querySelector('.toggle-indicator');
  cb.checked = !cb.checked;
  el.classList.toggle('active', cb.checked);
  ind.textContent = cb.checked ? '✓' : '';
}

['opt-upper','opt-digits','opt-symbols','opt-noambig'].forEach(id => {
  document.getElementById(id).addEventListener('click', e => {
    e.preventDefault();
    toggleOpt(id);
  });
});

const genPwDisplay = document.getElementById('gen-pw-display');
const copyBtn      = document.getElementById('copy-btn');
const genMeta      = document.getElementById('gen-meta');
const genEntropy   = document.getElementById('gen-entropy');
const genScore     = document.getElementById('gen-score');

document.getElementById('gen-btn').addEventListener('click', async () => {
  const body = {
    length:           parseInt(lenSlider.value),
    use_uppercase:    document.querySelector('#opt-upper input').checked,
    use_digits:       document.querySelector('#opt-digits input').checked,
    use_symbols:      document.querySelector('#opt-symbols input').checked,
    exclude_ambiguous:document.querySelector('#opt-noambig input').checked,
  };

  genPwDisplay.textContent = '';
  genPwDisplay.className = 'gen-pw';
  genPwDisplay.innerHTML = '<span class="spinner"></span>';
  copyBtn.style.display = 'none';
  genMeta.style.display = 'none';

  try {
    const res = await fetch(`${API}/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Server error ${res.status}`);
    }

    const data = await res.json();
    genPwDisplay.textContent = data.password;
    copyBtn.style.display = '';
    genMeta.style.display = 'flex';
    genEntropy.textContent = data.entropy_bits;
    genScore.textContent   = data.score;
    copyBtn.classList.remove('copied');
    copyBtn.textContent = 'Copy';
  } catch (e) {
    genPwDisplay.className = 'gen-pw empty';
    genPwDisplay.textContent = e.message;
  }
});

copyBtn.addEventListener('click', async () => {
  const pw = genPwDisplay.textContent;
  if (!pw) return;
  try {
    await navigator.clipboard.writeText(pw);
    copyBtn.textContent = 'Copied!';
    copyBtn.classList.add('copied');
    setTimeout(() => {
      copyBtn.textContent = 'Copy';
      copyBtn.classList.remove('copied');
    }, 2000);
  } catch {
    copyBtn.textContent = 'Failed';
  }
});