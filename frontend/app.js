const API = '/api/tasks';
const listEl = document.getElementById('list');
const titleEl = document.getElementById('title');
const msgEl = document.getElementById('msg');

function showError(text) { msgEl.textContent = text || ''; }

async function load() {
  try {
    const res = await fetch(API);
    if (!res.ok) throw new Error('Server error ' + res.status);
    const tasks = await res.json();
    listEl.innerHTML = '';
    tasks.forEach(t => {
      const li = document.createElement('li');
      if (t.done) li.className = 'done';

      const cb = document.createElement('input');
      cb.type = 'checkbox';
      cb.checked = t.done;
      cb.onchange = () => toggle(t.id, cb.checked);

      const span = document.createElement('span');
      span.textContent = t.title;

      const del = document.createElement('button');
      del.className = 'del';
      del.textContent = 'Delete';
      del.onclick = () => remove(t.id);

      li.append(cb, span, del);
      listEl.appendChild(li);
    });
    showError('');
  } catch (e) {
    showError('Could not load tasks: ' + e.message);
  }
}

async function add() {
  const title = titleEl.value.trim();
  if (!title) return;
  const res = await fetch(API, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title })
  });
  if (!res.ok) { showError('Could not add task'); return; }
  titleEl.value = '';
  load();
}

async function toggle(id, done) {
  await fetch(API + '/' + id, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ done })
  });
  load();
}

async function remove(id) {
  await fetch(API + '/' + id, { method: 'DELETE' });
  load();
}

document.getElementById('addBtn').onclick = add;
titleEl.addEventListener('keydown', e => { if (e.key === 'Enter') add(); });
load();
