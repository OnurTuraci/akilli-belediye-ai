// =========================
// AKILLIBELEDIYE - BACKEND ENTEGRASYONLU SCRIPT
// Demo şikayet listesi yoktur. Tüm liste/harita verileri backendden gelir.
// =========================
const API_BASE_URL = "http://127.0.0.1:8000";

function escapeHtml(value) {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

async function apiGet(path) {
  const response = await fetch(`${API_BASE_URL}${path}`);
  if (!response.ok) throw new Error(await response.text());
  return await response.json();
}

// ---- NAV SCROLL ----
const nav = document.getElementById('mainNav');
if (nav) {
  window.addEventListener('scroll', () => nav.classList.toggle('scrolled', window.scrollY > 50));
}

// ---- COUNTER ----
function countUp(el, target, duration = 1000) {
  let start = 0;
  const step = Math.max(1, target / duration * 16);
  const timer = setInterval(() => {
    start += step;
    if (start >= target) {
      el.textContent = Number(target || 0).toLocaleString('tr');
      clearInterval(timer);
      return;
    }
    el.textContent = Math.floor(start).toLocaleString('tr');
  }, 16);
}

const obs = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      document.querySelectorAll('[data-target]').forEach(el => countUp(el, parseInt(el.dataset.target || '0')));
      obs.disconnect();
    }
  });
}, { threshold: 0.5 });
const heroStatsEl = document.querySelector('.hero-stats');
if (heroStatsEl) obs.observe(heroStatsEl);

// ---- REVEAL ----
const revObs = new IntersectionObserver(entries => {
  entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible'); });
}, { threshold: 0.1 });
document.querySelectorAll('.reveal,.reveal-left,.reveal-right').forEach(el => revObs.observe(el));

// ---- LAST UPDATE ----
const lastUpdateEl = document.getElementById('lastUpdate');
if (lastUpdateEl) {
  lastUpdateEl.textContent = new Date().toLocaleString('tr-TR', { hour: '2-digit', minute: '2-digit', day: '2-digit', month: 'long' });
}

// ---- PHOTOS ----
function handlePhotos(input) {
  const preview = document.getElementById('photoPreview');
  if (!preview) return;
  preview.innerHTML = '';
  Array.from(input.files || []).forEach(file => {
    const reader = new FileReader();
    reader.onload = e => {
      const img = document.createElement('img');
      img.src = e.target.result;
      img.className = 'photo-thumb';
      preview.appendChild(img);
    };
    reader.readAsDataURL(file);
  });
}

function priorityLabel(priority) {
  return { low: 'Düşük', medium: 'Orta', high: 'Yüksek', critical: 'Kritik' }[priority] || 'Belirlenmedi';
}
function priorityFrontend(priority) {
  return { low: 'dusuk', medium: 'orta', high: 'yuksek', critical: 'yuksek' }[priority] || 'dusuk';
}
function statusFrontend(status) {
  return { pending: 'beklemede', in_progress: 'islemde', resolved: 'cozuldu', rejected: 'cozuldu' }[status] || 'beklemede';
}
function statusLabel(status) {
  return { pending: 'Beklemede', in_progress: 'İşlemde', resolved: 'Çözüldü', rejected: 'Reddedildi' }[status] || 'Beklemede';
}
function formatDate(value) {
  if (!value) return '-';
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return '-';
  return d.toLocaleString('tr-TR', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' });
}
function riskToScore(risk) {
  return Math.max(1, Math.min(100, Number(risk || 1) * 10));
}

// ---- AI ANALYZE / ŞİKAYET GÖNDER ----
async function analyzeComplaint() {
  const aciklama = document.getElementById('aciklama')?.value.trim();
  const konum = document.getElementById('konum')?.value.trim();
  const imageInput = document.querySelector('#photoUpload input[type="file"]');
  const imageFile = imageInput?.files?.[0];

  if (!aciklama || !konum) {
    showToast('❌', 'Lütfen konum ve şikayet alanlarını doldurun.');
    return;
  }

  const btn = document.querySelector('.ai-analyze-btn');
  const oldText = btn ? btn.innerHTML : '';
  if (btn) { btn.innerHTML = '⏳ Gönderiliyor...'; btn.disabled = true; }

  try {
    let response;
    const fullText = `${konum} - ${aciklama}`;

    if (imageFile) {
      const formData = new FormData();
      formData.append('text', fullText);
      formData.append('image', imageFile);
      response = await fetch(`${API_BASE_URL}/complaints/with-image`, { method: 'POST', body: formData });
    } else {
      response = await fetch(`${API_BASE_URL}/complaints`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: fullText })
      });
    }

    if (!response.ok) throw new Error(await response.text());
    const data = await response.json();
    const c = data.complaint;

    const resultBox = document.getElementById('aiResult');
    const resultText = document.getElementById('aiResultText');
    const tagsEl = document.getElementById('aiResultTags');

    if (resultText) {
      resultText.innerHTML =
        `<strong>Başlık:</strong> ${escapeHtml(c.title)}<br>` +
        `<strong>Özet:</strong> ${escapeHtml(c.ai_summary || c.description || '-')}<br><br>` +
        `<strong>Yönlendirilen Birim:</strong> ${escapeHtml(c.department)} &nbsp;|&nbsp; ` +
        `<strong>Öncelik:</strong> ${escapeHtml(priorityLabel(c.priority))} &nbsp;|&nbsp; ` +
        `<strong>Risk:</strong> ${escapeHtml(c.risk_score)}/10<br>` +
        `<strong>Tahmini Süre:</strong> ${escapeHtml(c.estimated_solution_time)}<br>` +
        `<strong>AI Çözüm Önerisi:</strong> ${escapeHtml(c.recommended_action || '-')}<br><br>` +
        `<strong>Spam Riski:</strong> ${c.is_possible_spam ? '⚠️ Şüpheli Bildirim' : '✅ Güvenli'} ` +
        `<span style="opacity:.75">Güven: ${escapeHtml(c.trust_score || '-')}/10</span>`;
    }

    if (tagsEl) {
      tagsEl.innerHTML = '';
      [c.category, c.location, c.department].filter(Boolean).forEach(tag => {
        const span = document.createElement('span');
        span.className = 'ai-tag';
        span.textContent = '#' + tag;
        tagsEl.appendChild(span);
      });
    }

    resultBox?.classList.add('show');
    showToast('✅', 'Şikayet veritabanına kaydedildi.');

    document.getElementById('aciklama').value = '';
    document.getElementById('konum').value = '';
    if (imageInput) imageInput.value = '';
    const preview = document.getElementById('photoPreview');
    if (preview) preview.innerHTML = '';

    await loadIndexComplaints(currentFilter);
    await initCitizenMap();
    await loadHeroStats();
  } catch (err) {
    console.error(err);
    showToast('❌', 'Backend bağlantısı kurulamadı. API çalışıyor mu kontrol edin.');
  } finally {
    if (btn) { btn.innerHTML = oldText || '🤖 Gönder'; btn.disabled = false; }
  }
}

// ---- INDEX AKTİF ŞİKAYET LİSTESİ ----
let indexComplaints = [];
let currentFilter = 'hepsi';

function convertComplaint(c) {
  return {
    id: c.id,
    subject: c.title || c.category || 'Şikayet',
    location: c.location || 'Belirtilmedi',
    priority: priorityFrontend(c.priority),
    priorityText: priorityLabel(c.priority),
    status: statusFrontend(c.status),
    statusText: statusLabel(c.status),
    score: riskToScore(c.risk_score),
    date: formatDate(c.created_at),
    department: c.department || 'Birim belirlenmedi',
    recommendation: c.recommended_action || c.ai_summary || 'İlgili ekip tarafından incelenmelidir.'
  };
}

async function loadIndexComplaints(filter = 'hepsi') {
  currentFilter = filter;
  const rows = document.getElementById('complaintRows');
  if (!rows) return;

  rows.innerHTML = `<div class="complaint-row" style="grid-template-columns:1fr;cursor:default"><div style="color:rgba(255,255,255,.65)">Veritabanındaki şikayetler yükleniyor...</div></div>`;

  try {
    const data = await apiGet('/complaints?order=desc&limit=20');
    indexComplaints = Array.isArray(data) ? data.map(convertComplaint) : [];
    renderComplaints(filter);
  } catch (err) {
    console.error('Aktif şikayet listesi alınamadı:', err);
    indexComplaints = [];
    rows.innerHTML = `<div class="complaint-row" style="grid-template-columns:1fr;cursor:default"><div style="color:rgba(255,255,255,.72)">Backend bağlantısı alınamadı veya veritabanında kayıt yok. Demo veri gösterilmiyor.</div></div>`;
  }
}

function renderComplaints(filter = 'hepsi') {
  currentFilter = filter;
  const rows = document.getElementById('complaintRows');
  if (!rows) return;

  rows.innerHTML = '';
  const filtered = filter === 'hepsi' ? indexComplaints : indexComplaints.filter(c => c.status === filter);

  if (!filtered.length) {
    rows.innerHTML = `<div class="complaint-row" style="grid-template-columns:1fr;cursor:default"><div style="color:rgba(255,255,255,.65)">Bu kritere uygun veritabanı şikayeti bulunamadı.</div></div>`;
    return;
  }

  filtered.forEach(c => {
    const scoreColor = c.score > 80 ? '#8b2520' : c.score > 60 ? '#d97706' : '#2b7a4b';
    rows.innerHTML += `
      <div class="complaint-row" onclick="showToast('📋','Şikayet #${c.id} veritabanından getirildi')">
        <div>
          <div class="complaint-subject">${escapeHtml(c.subject)}</div>
          <div class="complaint-location">📍 ${escapeHtml(c.location)}</div>
          <div class="complaint-location">🏢 ${escapeHtml(c.department)}</div>
          <div class="complaint-location">🤖 ${escapeHtml(c.recommendation)}</div>
        </div>
        <div>
          <span class="priority-indicator p-${c.priority}"></span>
          <span style="font-size:13px;color:rgba(255,255,255,.7)">${escapeHtml(c.priorityText)}</span>
        </div>
        <div><span class="status-badge status-${c.status}">${escapeHtml(c.statusText)}</span></div>
        <div class="ai-score"><div class="score-bar"><div class="score-fill" style="width:${c.score}%;background:${scoreColor}"></div></div>${c.score}</div>
        <div style="font-size:13px;color:rgba(255,255,255,.5)">${escapeHtml(c.date)}</div>
      </div>`;
  });
}

function filterComplaints(btn, filter) {
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn?.classList.add('active');
  renderComplaints(filter);
}

// ---- HERO STATS / PANEL STATS ----
async function loadHeroStats() {
  try {
    const overview = await apiGet('/dashboard/overview');
    const s = overview.summary || {};
    const statEls = document.querySelectorAll('.hero-stat-num');
    if (statEls[0]) statEls[0].textContent = Number(s.total_complaints || 0).toLocaleString('tr');
    if (statEls[1]) {
      const total = Number(s.total_complaints || 0);
      const resolved = Number(s.resolved_complaints || 0);
      statEls[1].textContent = total ? Math.round((resolved / total) * 100).toLocaleString('tr') : '0';
    }
    if (statEls[2]) statEls[2].textContent = '0';
    if (statEls[3]) statEls[3].textContent = Number(s.total_complaints || 0).toLocaleString('tr');

    const panelStats = document.querySelectorAll('.panel-stat-num');
    if (panelStats[0]) panelStats[0].textContent = Number(s.pending_complaints || 0).toLocaleString('tr');
    if (panelStats[1]) panelStats[1].textContent = Number(s.in_progress_complaints || 0).toLocaleString('tr');
    if (panelStats[2]) panelStats[2].textContent = Number(s.resolved_complaints || 0).toLocaleString('tr');
    if (panelStats[3]) panelStats[3].textContent = 'AI';
  } catch (err) {
    console.warn('Dashboard overview alınamadı:', err);
  }
}

// ---- CHATBOT ----
function toggleChatbot() {
  const box = document.getElementById('chatbotBox');
  if (!box) return;
  box.style.display = box.style.display === 'flex' ? 'none' : 'flex';
}

async function sendChat() {
  const input = document.getElementById('chatInput');
  const msg = input?.value.trim();
  if (!msg) return;

  const area = document.getElementById('chatMessages');
  area.innerHTML += `<div class="user-msg">${escapeHtml(msg)}</div>`;
  input.value = '';
  area.scrollTop = area.scrollHeight;

  const loadingId = 'chat-loading-' + Date.now();
  area.innerHTML += `<div class="bot-msg" id="${loadingId}">Yanıt hazırlanıyor...</div>`;

  try {
    const response = await fetch(`${API_BASE_URL}/chatbot`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: msg })
    });
    if (!response.ok) throw new Error(await response.text());
    const data = await response.json();
    const r = data.response || {};
    document.getElementById(loadingId).outerHTML = `<div class="bot-msg">${escapeHtml(r.answer || 'Cevap alınamadı.')}<br><br><strong>Birim:</strong> ${escapeHtml(r.related_department || 'Bilinmiyor')}<br><strong>Güven:</strong> ${escapeHtml(r.confidence || '-')}/10<br><strong>Öneri:</strong> ${escapeHtml(r.suggested_action || '-')}</div>`;
  } catch (err) {
    console.error(err);
    document.getElementById(loadingId).outerHTML = `<div class="bot-msg">Backend bağlantısı alınamadı. Lütfen API çalışıyor mu kontrol edin.</div>`;
  }
  area.scrollTop = area.scrollHeight;
}

const chatInputEl = document.getElementById('chatInput');
if (chatInputEl) chatInputEl.addEventListener('keypress', e => { if (e.key === 'Enter') sendChat(); });

// ---- CONTACT ----
function sendContact() { showToast('✅', 'Mesajınız iletildi. En kısa sürede dönüş yapılacak.'); }
function showToast(icon, msg) {
  const t = document.getElementById('toast');
  if (!t) return;
  const ti = document.getElementById('toastIcon');
  const tm = document.getElementById('toastMsg');
  if (ti) ti.textContent = icon;
  if (tm) tm.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 4000);
}

// ---- HARİTA: VERİTABANI UYUMLU ----
const locationCoordinates = {
  'Yakutiye': [39.9055, 41.2722],
  'Cumhuriyet': [39.9055, 41.2722],
  'Gez': [39.9150, 41.2500],
  'Atatürk Üniversitesi': [39.8970, 41.2420],
  'Üniversite': [39.8970, 41.2420],
  'Kampüs': [39.8970, 41.2420],
  'Palandöken': [39.8800, 41.2600],
  'Yenişehir': [39.8800, 41.2600],
  'Aziziye': [39.8900, 41.1900],
  'Dadaşkent': [39.8900, 41.1900],
  'Şükrüpaşa': [39.9210, 41.2850],
  'Yıldızkent': [39.8900, 41.2750],
  'Otogar': [39.9043, 41.2350],
  'Terminal': [39.9043, 41.2350],
  'Lalapaşa': [39.9090, 41.2750]
};

function coordinatesForLocation(location) {
  const text = String(location || 'Belirtilmedi');
  for (const key in locationCoordinates) {
    if (text.toLowerCase().includes(key.toLowerCase())) return locationCoordinates[key];
  }
  let hash = 0;
  for (let i = 0; i < text.length; i++) hash = ((hash << 5) - hash) + text.charCodeAt(i) | 0;
  const latOffset = ((Math.abs(hash) % 100) / 100 - 0.5) * 0.045;
  const lngOffset = ((Math.abs(hash >> 3) % 100) / 100 - 0.5) * 0.045;
  return [39.9043 + latOffset, 41.2679 + lngOffset];
}
function mapColorByDensity(count, avgRisk) {
  const risk = Number(avgRisk || 1), total = Number(count || 0);
  if (risk >= 7 || total >= 5) return '#8b2520';
  if (risk >= 4 || total >= 2) return '#d97706';
  return '#2b7a4b';
}
function mapRadiusByDensity(count, avgRisk) {
  return Math.max(180, Math.min(900, Number(count || 1) * 120 + Number(avgRisk || 1) * 35));
}
async function fetchDatabaseHeatmap() {
  try {
    const overview = await apiGet('/dashboard/overview');
    if (Array.isArray(overview.heatmap)) return overview.heatmap;
  } catch (err) { console.warn('overview heatmap alınamadı:', err); }

  try {
    const complaints = await apiGet('/complaints?order=desc&limit=500');
    const grouped = {};
    complaints.forEach(c => {
      const loc = c.location || 'Belirtilmedi';
      if (!grouped[loc]) grouped[loc] = { location: loc, complaint_count: 0, total_risk_score: 0, categories: {} };
      grouped[loc].complaint_count += 1;
      grouped[loc].total_risk_score += Number(c.risk_score || 1);
      const cat = c.category || 'Genel Talep';
      grouped[loc].categories[cat] = (grouped[loc].categories[cat] || 0) + 1;
    });
    return Object.values(grouped).map(item => {
      item.average_risk_score = Math.round((item.total_risk_score / item.complaint_count) * 100) / 100;
      item.dominant_category = Object.entries(item.categories).sort((a,b) => b[1] - a[1])[0]?.[0] || 'Genel Talep';
      return item;
    });
  } catch (err) {
    console.warn('complaints heatmap alınamadı:', err);
    return [];
  }
}

let citizenMapInstance = null;
let citizenMapLayers = [];
async function initCitizenMap() {
  const mapEl = document.getElementById('citizenMap');
  if (!mapEl || typeof L === 'undefined') return;

  if (!citizenMapInstance) {
    citizenMapInstance = L.map('citizenMap', { scrollWheelZoom: true, zoomControl: true }).setView([39.9043, 41.2679], 13);
    L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', { attribution: '&copy; OpenStreetMap &copy; CARTO' }).addTo(citizenMapInstance);
  }

  citizenMapLayers.forEach(layer => citizenMapInstance.removeLayer(layer));
  citizenMapLayers = [];

  const heatmapData = await fetchDatabaseHeatmap();
  if (!heatmapData.length) {
    L.popup().setLatLng([39.9043, 41.2679]).setContent('Veritabanında haritada gösterilecek şikayet kaydı bulunamadı.').openOn(citizenMapInstance);
    setTimeout(() => citizenMapInstance.invalidateSize(), 500);
    return;
  }

  const bounds = [];
  heatmapData.forEach(item => {
    const coords = coordinatesForLocation(item.location);
    bounds.push(coords);
    const color = mapColorByDensity(item.complaint_count, item.average_risk_score);
    const circle = L.circle(coords, {
      color, fillColor: color, fillOpacity: 0.35, weight: 2,
      radius: mapRadiusByDensity(item.complaint_count, item.average_risk_score)
    }).addTo(citizenMapInstance).bindPopup(`<strong>${escapeHtml(item.location)}</strong><br>Şikayet Sayısı: ${escapeHtml(item.complaint_count)}<br>Ortalama Risk: ${escapeHtml(item.average_risk_score || '-')}<br>Kategori: ${escapeHtml(item.dominant_category || 'Belirlenmedi')}`);
    citizenMapLayers.push(circle);
  });
  if (bounds.length > 1) citizenMapInstance.fitBounds(bounds, { padding: [35, 35], maxZoom: 14 });
  setTimeout(() => citizenMapInstance.invalidateSize(), 500);
}

window.addEventListener('DOMContentLoaded', async () => {
  await loadHeroStats();
  await loadIndexComplaints('hepsi');
  setTimeout(initCitizenMap, 300);
});
