// ======================================================
// AKILLI BELEDİYE AI
// GELİŞMİŞ YETKİLİ PANELİ SCRIPT
// Dinamik Harita + Canlı Grafik + AI Dashboard
// ======================================================


// ======================================================
// SEKME GEÇİŞLERİ
// ======================================================

function switchTab(tabId, element) {

  document.querySelectorAll('.view-section').forEach(el => {
    el.classList.remove('active');
  });

  document.getElementById(tabId).classList.add('active');

  document.querySelectorAll('.nav-item').forEach(el => {
    el.classList.remove('active');
  });

  element.classList.add('active');

  const title = document.getElementById('pageTitle');
  const desc = document.getElementById('pageDesc');
  const pendingHeader = document.getElementById('pendingHeader');

  if(tabId === 'view-sikayetler') {

    title.textContent = "Şikayet Yönetim Merkezi";
    desc.textContent = "Yapay zeka analizli gelen kutusu ve operasyon atama ekranı.";

    pendingHeader.style.display = "block";

  }

  else if(tabId === 'view-analiz') {

    title.textContent = "AI Karar Destek & Analitik";
    desc.textContent = "Bölgesel yoğunluk haritaları ve performans grafikleri.";

    pendingHeader.style.display = "none";

    initCharts();
    updateMetrics();

  }

  else if(tabId === 'view-harita') {

    title.textContent = "Canlı Operasyon Haritası";
    desc.textContent = "Erzurum geneli anlık şikayet lokasyonları.";

    pendingHeader.style.display = "none";

    setTimeout(() => {

      initMap();

    }, 100);

  }

}



// ======================================================
// DEMO VERİLERİ
// ======================================================

let complaintsData = [

  {
    id: 101,
    userName: "Ahmet Yılmaz",
    userTotalComplaints: 2,

    dateTimestamp: Date.now() - 1000 * 60 * 30,
    dateText: "Bugün, 14:30",

    location: "Yakutiye, Cumhuriyet Cad.",
    district: "Yakutiye",

    lat: 39.9055,
    lng: 41.2722,

    text: "Ana caddede büyük bir su borusu patladı, yola su taşıyor.",

    priority: 3,
    status: "beklemede",
    isSpam: false
  },

  {
    id: 102,
    userName: "Ayşe Kaya",
    userTotalComplaints: 1,

    dateTimestamp: Date.now() - 1000 * 60 * 60 * 2,
    dateText: "Bugün, 12:10",

    location: "Palandöken, Yenişehir",
    district: "Palandöken",

    lat: 39.8800,
    lng: 41.2600,

    text: "Park aydınlatmaları çalışmıyor.",

    priority: 2,
    status: "islemde",
    isSpam: false
  },

  {
    id: 103,
    userName: "Mehmet Demir",
    userTotalComplaints: 4,

    dateTimestamp: Date.now() - 1000 * 60 * 60 * 5,
    dateText: "Bugün, 10:15",

    location: "Aziziye, Dadaşkent",
    district: "Aziziye",

    lat: 39.9200,
    lng: 41.2100,

    text: "Çöp konteynerleri dolu ve kötü koku yayıyor.",

    priority: 2,
    status: "beklemede",
    isSpam: false
  },

  {
    id: 104,
    userName: "Onur T.",
    userTotalComplaints: 3,

    dateTimestamp: Date.now() - 1000 * 60 * 15,
    dateText: "Bugün, 15:10",

    location: "Atatürk Üniversitesi",
    district: "Yakutiye",

    lat: 39.8970,
    lng: 41.2420,

    text: "Kampüs yolunda buzlanma var.",

    priority: 3,
    status: "beklemede",
    isSpam: false
  }

];



// ======================================================
// ÖNCELİK
// ======================================================

function getPriorityText(level) {

  if(level === 3) {
    return {
      text: "🚨 KRİTİK",
      class: "p-3"
    };
  }

  if(level === 2) {
    return {
      text: "🟠 ORTA",
      class: "p-2"
    };
  }

  return {
    text: "🟢 DÜŞÜK",
    class: "p-1"
  };

}



function getStatusClass(status) {

  if(status === 'beklemede') return 'beklemede';
  if(status === 'islemde') return 'islemde';
  if(status === 'cozuldu') return 'cozuldu';

  return '';

}



// ======================================================
// ŞİKAYETLERİ ÇİZ
// ======================================================

function renderComplaints(data) {

  const container = document.getElementById('complaintsContainer');

  container.innerHTML = '';

  let pending = 0;

  data.forEach(item => {

    if(item.status === 'beklemede') {
      pending++;
    }

    const pri = getPriorityText(item.priority);

    const riskScore = Math.floor(Math.random() * 30) + 70;

    const cardHTML = `

      <div class="complaint-card priority-${item.priority}">

        <div class="card-left">

          <div class="card-header">

            <div class="user-info">

              👤 ${item.userName}

              <span class="user-badge">
                ${item.userTotalComplaints} Bildirim
              </span>

            </div>

            <div class="date-info">
              🕒 ${item.dateText}
            </div>

          </div>

          <div class="complaint-text">
            ${item.text}
          </div>

          <div class="card-meta">

            <span class="meta-item">
              📍 ${item.location}
            </span>

            <span class="meta-item safe-alert">
              ✅ AI Analizi Güvenli
            </span>

            <span class="meta-item">
              🤖 Risk Skoru: %${riskScore}
            </span>

          </div>

        </div>

        <div class="card-right">

          <div>

            <div class="status-label">
              Operasyon Durumu
            </div>

            <select
              class="status-select ${getStatusClass(item.status)}"
              onchange="updateStatus(${item.id}, this)"
            >

              <option value="beklemede"
                ${item.status === 'beklemede' ? 'selected' : ''}>
                ⏳ Beklemede
              </option>

              <option value="islemde"
                ${item.status === 'islemde' ? 'selected' : ''}>
                🚧 İşlemde
              </option>

              <option value="cozuldu"
                ${item.status === 'cozuldu' ? 'selected' : ''}>
                ✅ Çözüldü
              </option>

            </select>

          </div>

          <div style="text-align:right;">

            <div class="status-label">
              Öncelik
            </div>

            <span class="priority-badge ${pri.class}">
              ${pri.text}
            </span>

          </div>

        </div>

      </div>

    `;

    container.innerHTML += cardHTML;

  });

  document.getElementById('pendingCount').textContent = pending;

}



// ======================================================
// DURUM GÜNCELLE
// ======================================================

function updateStatus(id, selectElement) {

  const newStatus = selectElement.value;

  const complaint = complaintsData.find(c => c.id === id);

  if(complaint) {
    complaint.status = newStatus;
  }

  showToast(
    `✅ Şikayet #${id} güncellendi`
  );

  applyFiltersAndSort();

  updateMetrics();

  refreshCharts();

}



// ======================================================
// FİLTRELEME + SIRALAMA
// ======================================================

function applyFiltersAndSort() {

  const sortVal = document.getElementById('sortSelect').value;

  let filteredData = [...complaintsData];

  if(sortVal === 'newest') {

    filteredData.sort((a,b) => {
      return b.dateTimestamp - a.dateTimestamp;
    });

  }

  else if(sortVal === 'priority-desc') {

    filteredData.sort((a,b) => {
      return b.priority - a.priority;
    });

  }

  renderComplaints(filteredData);

}



// ======================================================
// TOAST
// ======================================================

function showToast(message) {

  const toast = document.getElementById('toast');

  toast.textContent = message;

  toast.classList.add('show');

  setTimeout(() => {

    toast.classList.remove('show');

  }, 3000);

}



// ======================================================
// HARİTA
// ======================================================

let map;
let mapInitialized = false;
let mapLayers = [];

function initMap() {

  if(!mapInitialized) {

    map = L.map('mapContainer', {
      scrollWheelZoom: true,
      zoomControl: true
    }).setView([39.9043, 41.2679], 12);

    L.tileLayer(
      'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',
      {
        attribution: '&copy; OpenStreetMap'
      }
    ).addTo(map);

    mapInitialized = true;

  }

  clearMapLayers();

  renderHeatZones();

  renderComplaintMarkers();

  map.invalidateSize();

}



// ======================================================
// HARİTA TEMİZLE
// ======================================================

function clearMapLayers() {

  mapLayers.forEach(layer => {
    map.removeLayer(layer);
  });

  mapLayers = [];

}



// ======================================================
// ŞİKAYET MARKERLARI
// ======================================================

function renderComplaintMarkers() {

  complaintsData.forEach(item => {

    let color = '#2b7a4b';

    if(item.priority === 3) {
      color = '#8b2520';
    }

    else if(item.priority === 2) {
      color = '#d97706';
    }

    const circle = L.circle([item.lat, item.lng], {

      color: color,
      fillColor: color,
      fillOpacity: 0.35,

      radius: item.priority * 90

    }).addTo(map);

    circle.bindPopup(`

      <div style="font-family:Inter,sans-serif; width:250px;">

        <h3 style="margin-bottom:10px;">
          ${item.location}
        </h3>

        <p style="margin-bottom:10px;">
          ${item.text}
        </p>

        <strong>Durum:</strong> ${item.status}<br>
        <strong>Öncelik:</strong> ${item.priority}

      </div>

    `);

    mapLayers.push(circle);

  });

}



// ======================================================
// YOĞUNLUK HARİTASI
// ======================================================

function renderHeatZones() {

  const districtCounts = {};

  complaintsData.forEach(item => {

    if(!districtCounts[item.district]) {

      districtCounts[item.district] = {

        count: 0,
        lat: item.lat,
        lng: item.lng

      };

    }

    districtCounts[item.district].count++;

  });

  Object.values(districtCounts).forEach(d => {

    let color = '#2b7a4b';

    if(d.count >= 3) {
      color = '#d97706';
    }

    if(d.count >= 5) {
      color = '#8b2520';
    }

    const heat = L.circle([d.lat, d.lng], {

      color: color,
      fillColor: color,
      fillOpacity: 0.12,

      radius: d.count * 350

    }).addTo(map);

    mapLayers.push(heat);

  });

}



// ======================================================
// İSTATİSTİKLER
// ======================================================

function getDistrictStats() {

  const stats = {};

  complaintsData.forEach(c => {

    if(!stats[c.district]) {
      stats[c.district] = 0;
    }

    stats[c.district]++;

  });

  return stats;

}



function getStatusStats() {

  let pending = 0;
  let processing = 0;
  let solved = 0;

  complaintsData.forEach(c => {

    if(c.status === 'beklemede') pending++;
    else if(c.status === 'islemde') processing++;
    else solved++;

  });

  return [pending, processing, solved];

}



function getTopDistrict() {

  const stats = getDistrictStats();

  return Object.keys(stats).reduce((a,b) => {
    return stats[a] > stats[b] ? a : b;
  });

}



// ======================================================
// METRİKLER
// ======================================================

function updateMetrics() {

  const total = complaintsData.length;

  const critical = complaintsData.filter(c => {
    return c.priority === 3;
  }).length;

  const solved = complaintsData.filter(c => {
    return c.status === 'cozuldu';
  }).length;

  const topDistrict = getTopDistrict();

  const metricValues = document.querySelectorAll('.metric-value');

  if(metricValues.length >= 3) {

    metricValues[0].textContent =
      "%" + Math.round((critical / total) * 100);

    metricValues[1].textContent =
      solved;

    metricValues[2].textContent =
      topDistrict;

  }

}



// ======================================================
// GRAFİKLER
// ======================================================

let districtChart;
let performanceChart;
let chartsInitialized = false;

function initCharts() {

  if(chartsInitialized) {

    refreshCharts();
    return;

  }

  chartsInitialized = true;

  const districtStats = getDistrictStats();

  const ctx1 =
    document.getElementById('districtChart').getContext('2d');

  districtChart = new Chart(ctx1, {

    type: 'doughnut',

    data: {

      labels: Object.keys(districtStats),

      datasets: [{

        data: Object.values(districtStats),

        backgroundColor: [
          '#1e3a5f',
          '#8b2520',
          '#2b7a4b',
          '#d97706'
        ],

        borderWidth: 0

      }]

    },

    options: {

      responsive: true,
      cutout: '70%'

    }

  });

  const statusStats = getStatusStats();

  const ctx2 =
    document.getElementById('performanceChart').getContext('2d');

  performanceChart = new Chart(ctx2, {

    type: 'bar',

    data: {

      labels: [
        'Beklemede',
        'İşlemde',
        'Çözüldü'
      ],

      datasets: [{

        label: 'Şikayet Durumu',

        data: statusStats,

        backgroundColor: [
          '#d97706',
          '#1d4ed8',
          '#2b7a4b'
        ],

        borderRadius: 6

      }]

    },

    options: {

      responsive: true,

      scales: {

        y: {
          beginAtZero: true
        }

      }

    }

  });

}



// ======================================================
// GRAFİK YENİLE
// ======================================================

function refreshCharts() {

  if(!districtChart || !performanceChart) return;

  const districtStats = getDistrictStats();

  districtChart.data.labels =
    Object.keys(districtStats);

  districtChart.data.datasets[0].data =
    Object.values(districtStats);

  districtChart.update();

  const statusStats = getStatusStats();

  performanceChart.data.datasets[0].data =
    statusStats;

  performanceChart.update();

}



// ======================================================
// SAHTE YENİ ŞİKAYET ÜRET
// ======================================================

function generateFakeComplaint() {

  const districts = [

    {
      name: "Yakutiye",
      lat: 39.9055,
      lng: 41.2722
    },

    {
      name: "Palandöken",
      lat: 39.8800,
      lng: 41.2600
    },

    {
      name: "Aziziye",
      lat: 39.9200,
      lng: 41.2100
    }

  ];

  const texts = [

    "Yolda çukur oluştu.",
    "Su kesintisi yaşanıyor.",
    "Çöp konteyneri dolu.",
    "Kaldırım taşı kırılmış.",
    "Sokak lambası çalışmıyor."

  ];

  const randomDistrict =
    districts[Math.floor(Math.random() * districts.length)];

  return {

    id: Date.now(),

    userName: "Yeni Vatandaş",

    userTotalComplaints:
      Math.floor(Math.random() * 5) + 1,

    dateTimestamp: Date.now(),

    dateText: "Az Önce",

    location: randomDistrict.name,

    district: randomDistrict.name,

    lat: randomDistrict.lat,
    lng: randomDistrict.lng,

    text:
      texts[Math.floor(Math.random() * texts.length)],

    priority:
      Math.floor(Math.random() * 3) + 1,

    status: "beklemede",

    isSpam: false

  };

}



// ======================================================
// CANLI SİMÜLASYON
// ======================================================

setInterval(() => {

  const newComplaint = generateFakeComplaint();

  complaintsData.push(newComplaint);

  applyFiltersAndSort();

  updateMetrics();

  refreshCharts();

  if(mapInitialized) {

    initMap();

  }

  showToast(
    "🚨 Yeni şikayet sisteme düştü!"
  );

}, 20000);



// ======================================================
// SAYFA YÜKLENDİĞİNDE
// ======================================================

window.onload = () => {

  applyFiltersAndSort();

  updateMetrics();

};