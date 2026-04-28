// Tasks
const host = location.hostname || '127.0.0.1';
const API_BASE = (host === 'localhost' || host === '127.0.0.1') ? 'http://localhost:8000' : '';

// Firebase client-side config (replace or use the provided config)
const firebaseConfig = {
  apiKey: "AIzaSyCjLHUV0D44mKPsIAINI8gV6rDZHfLaTL0",
  authDomain: "task-manager-app-6d7f4.firebaseapp.com",
  projectId: "task-manager-app-6d7f4",
  storageBucket: "task-manager-app-6d7f4.firebasestorage.app",
  messagingSenderId: "773413395473",
  appId: "1:773413395473:web:3091f824299e46fa22a5b0",
  measurementId: "G-R7BE1VP104"
};

// Initialize Firebase app (compat)
if (window.firebase && !window.firebase.apps?.length) {
  firebase.initializeApp(firebaseConfig);
}

function el(id){
  if (!el._cache) el._cache = {};
  if (el._cache[id]) return el._cache[id];
  const node = document.getElementById(id);
  el._cache[id] = node;
  return node;
}

el.clearCache = ()=>{ el._cache = {}; }

function setToken(t){localStorage.setItem('idToken', t)}
function getToken(){return localStorage.getItem('idToken')}
function authHeaders(){const t = getToken(); return t? { 'Authorization': 'Bearer '+t } : {}} 

function showMessage(msg, opts={level:'info', live:true}){
  const node = el('auth-result');
  if (!node) return;
  node.textContent = msg;
  node.className = opts.level === 'error' ? 'msg error' : 'msg';
  if (opts.live){ node.classList.remove('sr-only'); }
}

function setLoading(on){
  const spinner = el('spinner');
  const submitBtns = document.querySelectorAll('.btn, button[type=submit]');
  if (spinner) spinner.hidden = !on;
  submitBtns.forEach(b=>{ b.disabled = !!on; });
}

async function post(path, body){
  setLoading(true);
  try {
    const res = await fetch(API_BASE + path, {method:'POST',headers: { 'Content-Type':'application/json', ...authHeaders()}, body: JSON.stringify(body)});
    const text = await res.text();
    let data = null;
    try { data = text ? JSON.parse(text) : null; } catch (e){ data = text; }
    if (!res.ok) {
      throw new Error(typeof data === 'string' ? data : (data && data.error) ? data.error : `HTTP ${res.status}`);
    }
    return data;
  } finally { setLoading(false); }
}

async function get(path){
  setLoading(true);
  try {
    const res = await fetch(API_BASE + path, {headers: {...authHeaders()}});
    const text = await res.text();
    let data = null;
    try { data = text ? JSON.parse(text) : null; } catch (e){ data = text; }
    if (!res.ok) {
      throw new Error(typeof data === 'string' ? data : (data && data.error) ? data.error : `HTTP ${res.status}`);
    }
    return data;
  } finally { setLoading(false); }
}

function escapeHtml(s){
  return String(s).replace(/[&<>\"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',"'":'&#39;'}[c]));
}

function showTasksUI(){ el('auth').hidden=true; el('tasks-section').hidden=false }
function hideTasksUI(){ el('auth').hidden=false; el('tasks-section').hidden=true }

document.addEventListener('DOMContentLoaded', ()=>{
  // clear any stale cache and re-cache common nodes
  el.clearCache();
  // Attach listeners
  const btnRegister = el('btn-register');
  const btnLogin = el('btn-login');
  const btnLogout = el('btn-logout');
  const authForm = el('auth-form');
  const taskForm = el('task-form');

  if (btnRegister) btnRegister.addEventListener('click', async ()=>{
    try {
      const email = el('email').value, pw = el('password').value;
      // Use Firebase client SDK to create user
      const credential = await firebase.auth().createUserWithEmailAndPassword(email, pw);
      showMessage('Registered. Logging in...');
      const idToken = await credential.user.getIdToken();
      if (idToken) { setToken(idToken); showTasksUI(); await loadTasks(); }
    } catch (e) { showMessage(e.message || String(e), {level:'error'}); }
  });

  if (btnLogin) btnLogin.addEventListener('click', async ()=>{
    try {
      const email = el('email').value, pw = el('password').value;
      // Use Firebase client SDK to sign in
      const credential = await firebase.auth().signInWithEmailAndPassword(email, pw);
      const idToken = await credential.user.getIdToken();
      if (idToken){ setToken(idToken); showTasksUI(); await loadTasks(); }
      else { showMessage('Login failed', {level:'error'}); }
    } catch (e) { showMessage(e.message || String(e), {level:'error'}); }
  });

  if (btnLogout) btnLogout.addEventListener('click', ()=>{ localStorage.removeItem('idToken'); hideTasksUI(); showMessage('Logged out'); });

  if (taskForm) taskForm.addEventListener('submit', async (e)=>{
    e.preventDefault();
    try {
      const title = el('title').value, description = el('description').value;
      await post('/api/tasks', {title, description});
      el('title').value=''; el('description').value='';
      await loadTasks();
    } catch (err){ showMessage(err.message, {level:'error'}); }
  });

  // Initial state
  if (getToken()){ showTasksUI(); loadTasks(); } else { hideTasksUI(); }
});

async function loadTasks(){
  try {
    const tasks = await get('/api/tasks');
    const ul = el('tasks-list'); ul.innerHTML='';
    const empty = el('empty-tasks');
    if (!Array.isArray(tasks)) { ul.innerHTML='<li>Error loading tasks</li>'; empty && (empty.hidden=false); return }
    if (tasks.length === 0){ empty && (empty.hidden=false); return }
    empty && (empty.hidden=true);
    tasks.forEach(t=>{
      const li = document.createElement('li'); li.className='task';
      const status = t.status ? t.status : (t.completed ? 'done' : 'pending');
      const desc = t.description ? `<div class="meta">${escapeHtml(t.description)}</div>` : '';
      li.innerHTML = `<div class="task-head"><strong>${escapeHtml(t.title)}</strong><span class="status">${escapeHtml(status)}</span></div>${desc}`;
      ul.appendChild(li);
    })
  } catch (e){ showMessage(e.message, {level:'error'}); }
}
