const API = 'http://127.0.0.1:5000/api';
  let selectedType = 'readme';
  let lastOutput = '';

  function selectType(type, el) {
    selectedType = type;
    document.querySelectorAll('.doc-type').forEach(b => b.classList.remove('active'));
    el.classList.add('active');
  }

  function setStatus(state, text) {
    const dot  = document.getElementById('status-dot');
    const span = document.getElementById('status-text');
    dot.className = 'dot ' + state;
    span.textContent = text;
  }

  function toast(msg, type='ok') {
    const el = document.getElementById('toast');
    el.textContent = (type === 'ok' ? '✓ ' : '✗ ') + msg;
    el.className = 'toast show ' + type;
    setTimeout(() => el.classList.remove('show'), 3000);
  }

  function showSkeleton() {
    const body = document.getElementById('output-body');
    const lines = [90,70,85,55,80,65,75,50,88,60].map(w =>
      `<div class="skel-line" style="width:${w}%"></div>`
    ).join('');
    body.innerHTML = `<div class="skeleton">${lines}</div>`;
  }

  function showOutput(text) {
    lastOutput = text;
    const body = document.getElementById('output-body');
    const pre = document.createElement('div');
    pre.className = 'output-content';
    pre.textContent = text;
    body.innerHTML = '';
    body.appendChild(pre);
    document.getElementById('copy-btn').disabled = false;
    document.getElementById('save-btn').disabled = false;
  }

 async function ingest() {
    const path = document.getElementById('path-input').value.trim();

    if (!path) {
        toast('Please enter a codebase path', 'err');
        return;
    }

    const btn = document.getElementById('ingest-btn');
    btn.disabled = true;
    btn.innerHTML = '<span class="dot pulse" style="display:inline-block"></span> Indexing…';

    setStatus('pulse', 'Indexing codebase…');

    try {
        console.log("Sending:", path);

        const res = await fetch(`${API}/ingest`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ path })
        });

        const data = await res.json();
        console.log(data);

        if (!res.ok) {
            throw new Error(data.error || "Ingest failed");
        }

        setStatus("green", "Indexed ✓");
        toast("Codebase indexed successfully");

    } catch (e) {
        console.error(e);
        setStatus("red", "Ingest failed");
        toast(e.message, "err");
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<span>⬆</span> Index Codebase';
    }
}


  async function generate() {
    const query = document.getElementById('query-input').value.trim();
    const btn   = document.getElementById('gen-btn');
    const title = document.getElementById('output-title');

    btn.disabled = true;
    btn.innerHTML = '<span class="dot pulse" style="display:inline-block"></span> Generating…';
    title.textContent = 'Generating ' + selectedType + '…';
    showSkeleton();

    try {
      const body = { type: selectedType };
      if (query) body.query = query;

      const res = await fetch(`${API}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Generation failed');

      showOutput(data.content);
      title.textContent = selectedType.replace('_', ' ').toUpperCase();
      toast('Documentation generated');
    } catch (e) {
      document.getElementById('output-body').innerHTML = `
        <div class="empty">
          <div class="empty-icon">⚠</div>
          <h2>Generation failed</h2>
          <p>${e.message}</p>
        </div>`;
      title.textContent = 'Output';
      toast(e.message, 'err');
    } finally {
      btn.disabled = false;
      btn.innerHTML = '<span>✦</span> Generate Docs';
    }
  }

  function copyOutput() {
    navigator.clipboard.writeText(lastOutput).then(() => toast('Copied to clipboard'));
  }

  function saveOutput() {
    const blob = new Blob([lastOutput], { type: 'text/markdown' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = selectedType + '.md';
    a.click();
    toast('Saved as ' + selectedType + '.md');
  }