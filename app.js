// Smart Hospital Scoring & Navigation System
// Frontend Application Logic for Chennai Demo with Deep Traffic Evaluation

let map;
let patientMarker;
let hospitalMarkers = [];
let routeLine = null;
let currentCoords = { lat: 13.0418, lng: 80.2341 }; // Default: T. Nagar, Chennai
let currentPatientType = 'critical';
let currentAlgorithm = 'xgboost';
let currentTraffic = 'normal';
let lastEvaluationData = null;
let featureChart = null;

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
  initMap();
  loadLandmarks();
  triggerEvaluation();
  loadModelMetrics();
  loadSampleDemo();
});

// Tab Switcher
function switchTab(tabName) {
  // Hide all panels
  document.querySelectorAll('.tab-panel').forEach(panel => {
    panel.classList.add('hidden');
  });

  // Reset button styles
  document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.classList.remove('text-teal-700', 'bg-teal-50', 'border-teal-200');
    btn.classList.add('text-slate-600');
  });

  // Show target panel
  const targetPanel = document.getElementById(`panel-${tabName}`);
  if (targetPanel) {
    targetPanel.classList.remove('hidden');
  }

  // Highlight active button
  const activeBtn = document.getElementById(`tab-${tabName}`);
  if (activeBtn) {
    activeBtn.classList.add('text-teal-700', 'bg-teal-50', 'border-teal-200');
    activeBtn.classList.remove('text-slate-600');
  }

  // Refresh map rendering if map tab clicked
  if (tabName === 'dispatch' && map) {
    setTimeout(() => {
      map.invalidateSize();
    }, 200);
  }
}

// Leaflet Map Initialization
function initMap() {
  map = L.map('map', {
    zoomControl: true,
    scrollWheelZoom: true
  }).setView([13.0418, 80.2341], 12);

  // CartoDB Positron clean map tiles for medical styling
  L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/attributions">CARTO</a>',
    maxZoom: 19
  }).addTo(map);

  // Patient / Ambulance Icon (Pulsing marker)
  const patientIcon = L.divIcon({
    className: 'custom-patient-icon',
    html: `
      <div class="relative flex items-center justify-center">
        <span class="absolute w-8 h-8 rounded-full bg-red-500 opacity-60 animate-ping"></span>
        <div class="w-7 h-7 rounded-full bg-red-600 text-white flex items-center justify-center shadow-lg border-2 border-white text-xs font-bold">
          <i class="fa-solid fa-truck-medical text-[11px]"></i>
        </div>
      </div>
    `,
    iconSize: [28, 28],
    iconAnchor: [14, 14]
  });

  patientMarker = L.marker([currentCoords.lat, currentCoords.lng], {
    icon: patientIcon,
    draggable: true
  }).addTo(map);

  patientMarker.bindPopup("<b>Patient / Incident Location</b><br>Drag marker or click anywhere on Chennai map").openPopup();

  patientMarker.on('dragend', function (e) {
    const position = patientMarker.getLatLng();
    currentCoords.lat = position.lat;
    currentCoords.lng = position.lng;
    document.getElementById('landmarkSelect').value = 'custom';
    triggerEvaluation();
  });

  // Click on map to place patient location
  map.on('click', function (e) {
    currentCoords.lat = e.latlng.lat;
    currentCoords.lng = e.latlng.lng;
    patientMarker.setLatLng(e.latlng);
    document.getElementById('landmarkSelect').value = 'custom';
    triggerEvaluation();
  });
}

// Load Chennai Landmarks
async function loadLandmarks() {
  try {
    const res = await fetch('/api/landmarks');
    const landmarks = await res.json();
    const select = document.getElementById('landmarkSelect');
    select.innerHTML = '<option value="custom" disabled>Select Chennai Landmark / Area...</option>';
    
    landmarks.forEach((lm, index) => {
      const opt = document.createElement('option');
      opt.value = `${lm.lat},${lm.lng}`;
      opt.textContent = `${lm.name} (${lm.zone})`;
      if (index === 0) opt.selected = true;
      select.appendChild(opt);
    });

    const customOpt = document.createElement('option');
    customOpt.value = 'custom';
    customOpt.textContent = '📍 Custom Pinned Map Location';
    select.appendChild(customOpt);
  } catch (err) {
    console.error("Failed to load landmarks", err);
  }
}

function onLandmarkChange() {
  const select = document.getElementById('landmarkSelect');
  if (select.value === 'custom') return;
  const [lat, lng] = select.value.split(',').map(Number);
  currentCoords.lat = lat;
  currentCoords.lng = lng;
  patientMarker.setLatLng([lat, lng]);
  map.panTo([lat, lng]);
  triggerEvaluation();
}

function setPatientType(type) {
  currentPatientType = type;
  const btnCrit = document.getElementById('btn-patient-critical');
  const btnGen = document.getElementById('btn-patient-general');
  const hint = document.getElementById('patient-mode-hint');

  if (type === 'critical') {
    btnCrit.className = 'severity-btn py-2 px-2.5 rounded-xl border text-xs font-bold flex items-center justify-center gap-1.5 transition bg-rose-600 text-white border-rose-600 shadow-sm';
    btnGen.className = 'severity-btn py-2 px-2.5 rounded-xl border text-xs font-semibold flex items-center justify-center gap-1.5 transition bg-white text-slate-700 border-slate-300 hover:bg-slate-50';
    hint.textContent = 'Critical: Prioritizes ICU beds, trauma, and low emergency wait.';
    hint.className = 'text-[11px] text-rose-600 mt-1 font-medium';
  } else {
    btnCrit.className = 'severity-btn py-2 px-2.5 rounded-xl border text-xs font-semibold flex items-center justify-center gap-1.5 transition bg-white text-slate-700 border-slate-300 hover:bg-slate-50';
    btnGen.className = 'severity-btn py-2 px-2.5 rounded-xl border text-xs font-bold flex items-center justify-center gap-1.5 transition bg-teal-600 text-white border-teal-600 shadow-sm';
    hint.textContent = 'General: Prioritizes general bed availability, doctor count, and travel time.';
    hint.className = 'text-[11px] text-teal-600 mt-1 font-medium';
  }
  triggerEvaluation();
}

// Trigger Multi-Factor Evaluation via API with Traffic
async function triggerEvaluation() {
  currentAlgorithm = document.getElementById('algorithmSelect').value;
  currentTraffic = document.getElementById('trafficSelect').value;

  try {
    const response = await fetch('/api/score', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        lat: currentCoords.lat,
        lng: currentCoords.lng,
        patient_type: currentPatientType,
        algorithm: currentAlgorithm,
        traffic: currentTraffic
      })
    });

    const data = await response.json();
    lastEvaluationData = data;
    renderEvaluationResults(data);
  } catch (error) {
    console.error("Evaluation failed", error);
  }
}

// Render Evaluation Results on Map & Cards
function renderEvaluationResults(data) {
  const rec = data.recommended_hospital;
  const nearest = data.nearest_hospital;
  const ranked = data.ranked_hospitals;
  const comp = data.comparison;

  // 1. Update Recommended Card
  document.getElementById('rec-name').textContent = rec.hospital.name;
  document.getElementById('rec-locality').innerHTML = `<i class="fa-solid fa-location-dot text-teal-400"></i> ${rec.hospital.locality}`;
  document.getElementById('rec-corridor-tag').textContent = `Corridor: ${rec.corridor}`;
  document.getElementById('rec-score').textContent = rec.final_score.toFixed(1);
  document.getElementById('rec-dist').textContent = `${rec.distance_km} km`;
  document.getElementById('rec-eta').textContent = `${rec.travel_time_mins} min`;
  document.getElementById('rec-traffic-delay').textContent = `+${rec.traffic_delay_mins} min`;
  document.getElementById('rec-icu').textContent = `${rec.hospital.icu_beds_available} beds`;
  document.getElementById('rec-wait').textContent = rec.hospital.waiting_time_mins;
  document.getElementById('rec-beds').textContent = `${rec.hospital.available_beds} / ${rec.hospital.total_beds}`;
  document.getElementById('rec-readiness').textContent = rec.hospital.emergency_readiness;
  document.getElementById('rec-traffic-status').textContent = `${rec.traffic_label} (Level ${rec.traffic_level}/5)`;
  document.getElementById('badge-model-tag').textContent = `${data.algorithm_used.toUpperCase()} Score`;

  document.getElementById('rec-summary-text').textContent = comp.explanation;

  // 2. Update Contrast Callout ("Nearest != Best")
  const contrastBox = document.getElementById('contrast-details');
  const badge = document.getElementById('contrast-badge');
  
  if (comp.nearest_is_best) {
    badge.textContent = 'Nearest is Best!';
    badge.className = 'text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-100 text-emerald-800';
    contrastBox.innerHTML = `
      <p class="font-semibold text-emerald-900">Optimal Scenario:</p>
      <p>The geographically closest hospital <strong>${nearest.hospital.name}</strong> (${nearest.distance_km} km) has manageable traffic delay (+${nearest.traffic_delay_mins} min), sufficient ICU capacity, and low waiting times, making it the top recommended facility.</p>
    `;
  } else {
    badge.textContent = 'Nearest is NOT Best!';
    badge.className = 'text-[10px] font-bold px-2 py-0.5 rounded bg-rose-100 text-rose-800';
    contrastBox.innerHTML = `
      <div class="flex items-center justify-between text-[11px] font-bold border-b border-amber-200 pb-1 mb-1">
        <span>Nearest: ${nearest.hospital.name} (${nearest.distance_km} km)</span>
        <span class="text-rose-600">Score: ${nearest.final_score} (Rank #${nearest.rank})</span>
      </div>
      <p class="text-[11px] leading-relaxed">
        <strong>Traffic & Queue Warning:</strong> The closest hospital is physically closer by 
        <span class="font-bold text-amber-900">${(rec.distance_km - nearest.distance_km).toFixed(1)} km</span>, 
        but suffers a <strong>+${nearest.traffic_delay_mins} min traffic delay</strong> (${nearest.traffic_label} on ${nearest.corridor}) 
        and a <strong>${nearest.hospital.waiting_time_mins} min waiting queue</strong> with only 
        <strong>${nearest.hospital.icu_beds_available} ICU beds</strong>. 
        Routing to <strong>${rec.hospital.name}</strong> provides faster actual intervention with a 
        <strong class="text-emerald-700">${rec.final_score}/100</strong> suitability rating.
      </p>
    `;
  }

  // 3. Update Top 3 Quick Preview
  const top3Container = document.getElementById('top3-list');
  top3Container.innerHTML = '';
  ranked.slice(0, 3).forEach((item, idx) => {
    const isFirst = idx === 0;
    const div = document.createElement('div');
    div.className = `p-2.5 rounded-xl border ${isFirst ? 'border-emerald-300 bg-emerald-50/50' : 'border-slate-200 bg-slate-50'} flex items-center justify-between text-xs`;
    div.innerHTML = `
      <div class="flex items-center gap-2.5">
        <span class="w-5 h-5 rounded-full ${isFirst ? 'bg-emerald-600 text-white' : 'bg-slate-300 text-slate-700'} font-bold flex items-center justify-center text-[10px]">
          ${item.rank}
        </span>
        <div>
          <div class="font-bold text-slate-900">${item.hospital.name}</div>
          <div class="text-[10px] text-slate-500">${item.distance_km} km &bull; ETA: ${item.travel_time_mins}m (+${item.traffic_delay_mins}m traffic) &bull; ICU: ${item.hospital.icu_beds_available}</div>
        </div>
      </div>
      <div class="text-right">
        <span class="font-black text-sm ${isFirst ? 'text-emerald-600' : 'text-slate-700'}">${item.final_score}</span>
        <div class="text-[9px] text-slate-400">score</div>
      </div>
    `;
    top3Container.appendChild(div);
  });

  // 4. Update Leaflet Map Markers & Traffic-Aware Route Line
  hospitalMarkers.forEach(m => map.removeLayer(m));
  hospitalMarkers = [];

  if (routeLine) {
    map.removeLayer(routeLine);
    routeLine = null;
  }

  ranked.forEach(item => {
    const h = item.hospital;
    const isRecommended = (h.id === rec.hospital.id);
    const isNearest = (h.id === nearest.hospital.id);

    let pinColor = '#3b82f6'; // default blue
    let iconLabel = 'fa-hospital';
    let size = 26;

    if (isRecommended) {
      pinColor = '#10b981'; // emerald
      iconLabel = 'fa-star';
      size = 32;
    } else if (isNearest && !isRecommended) {
      pinColor = '#f59e0b'; // amber
      iconLabel = 'fa-clock';
      size = 28;
    }

    const customIcon = L.divIcon({
      className: 'custom-hosp-pin',
      html: `
        <div style="background-color: ${pinColor}; width: ${size}px; height: ${size}px;" 
             class="rounded-full text-white flex items-center justify-center shadow-md border-2 border-white text-xs cursor-pointer hover:scale-110 transition">
          <i class="fa-solid ${iconLabel} text-[11px]"></i>
        </div>
      `,
      iconSize: [size, size],
      iconAnchor: [size / 2, size / 2]
    });

    const marker = L.marker([h.lat, h.lng], { icon: customIcon }).addTo(map);

    const popupHtml = `
      <div class="text-xs p-1" style="min-width: 200px;">
        <div class="font-bold text-slate-900 border-b pb-1 mb-1.5 flex items-center justify-between">
          <span>${h.name}</span>
          <span class="bg-teal-100 text-teal-800 px-1.5 py-0.5 rounded font-black text-[11px]">#${item.rank}</span>
        </div>
        <div class="space-y-1 text-slate-600">
          <div><strong>ML Score:</strong> <span class="font-bold text-teal-700">${item.final_score}/100</span></div>
          <div><strong>Distance:</strong> ${item.distance_km} km</div>
          <div><strong>Traffic ETA:</strong> <span class="font-bold text-slate-900">${item.travel_time_mins} min</span> (+${item.traffic_delay_mins}m delay)</div>
          <div><strong>Traffic Level:</strong> ${item.traffic_label} (${item.traffic_level}/5)</div>
          <div><strong>Corridor:</strong> ${item.corridor}</div>
          <div><strong>ICU Available:</strong> <span class="font-bold text-amber-700">${h.icu_beds_available}</span> (${h.icu_availability})</div>
          <div><strong>Wait Time:</strong> ${h.waiting_time_mins} mins</div>
          <div><strong>Contact:</strong> ${h.contact}</div>
        </div>
      </div>
    `;
    marker.bindPopup(popupHtml);
    hospitalMarkers.push(marker);
  });

  // Dynamic Route Line Color based on Traffic Congestion
  let routeStrokeColor = '#059669'; // default emerald
  if (rec.traffic_level >= 5) {
    routeStrokeColor = '#dc2626'; // red - severe gridlock/monsoon
  } else if (rec.traffic_level >= 4) {
    routeStrokeColor = '#ea580c'; // dark orange - heavy peak
  } else if (rec.traffic_level <= 2) {
    routeStrokeColor = '#0891b2'; // teal - light/smooth
  }

  // Draw Navigation Polyline from Patient to Recommended Hospital
  const routePoints = [
    [currentCoords.lat, currentCoords.lng],
    [
      (currentCoords.lat + rec.hospital.lat) / 2 + 0.003,
      (currentCoords.lng + rec.hospital.lng) / 2 - 0.003
    ],
    [rec.hospital.lat, rec.hospital.lng]
  ];

  routeLine = L.polyline(routePoints, {
    color: routeStrokeColor,
    weight: 5,
    opacity: 0.85,
    dashArray: '8, 8',
    lineCap: 'round'
  }).addTo(map);

  document.getElementById('route-info-text').textContent = 
    `Direct to ${rec.hospital.name} &bull; ${rec.distance_km} km &bull; ETA: ${rec.travel_time_mins} mins (+${rec.traffic_delay_mins} min traffic)`;

  const badgeEl = document.getElementById('route-traffic-badge');
  const labelEl = document.getElementById('route-traffic-label');
  labelEl.textContent = `${rec.traffic_label} (Level ${rec.traffic_level}/5) &bull; +${rec.traffic_delay_mins}m delay`;

  if (rec.traffic_level >= 4) {
    badgeEl.className = 'px-2.5 py-1 rounded-full text-[11px] font-bold bg-rose-100 text-rose-800 flex items-center gap-1.5';
  } else if (rec.traffic_level === 3) {
    badgeEl.className = 'px-2.5 py-1 rounded-full text-[11px] font-bold bg-amber-100 text-amber-800 flex items-center gap-1.5';
  } else {
    badgeEl.className = 'px-2.5 py-1 rounded-full text-[11px] font-bold bg-emerald-100 text-emerald-800 flex items-center gap-1.5';
  }

  // Fit bounds
  const group = new L.featureGroup([patientMarker, ...hospitalMarkers]);
  map.fitBounds(group.getBounds().pad(0.12));

  // 5. Update Tab 2: Deep Dive Comparison
  updateComparisonTab(nearest, rec, comp);

  // 6. Update Tab 5: Full Table
  updateLeaderboardTable(ranked);
}

// Update Deep Dive Comparison (Tab 2)
function updateComparisonTab(nearest, rec, comp) {
  document.getElementById('comp-nearest-rank').textContent = `Rank #${nearest.rank}`;
  document.getElementById('comp-nearest-name').textContent = nearest.hospital.name;
  document.getElementById('comp-nearest-loc').textContent = nearest.hospital.locality;
  document.getElementById('comp-nearest-dist').textContent = `${nearest.distance_km} km`;
  document.getElementById('comp-nearest-time').textContent = `${nearest.travel_time_mins} mins`;
  document.getElementById('comp-nearest-traffic-delay').textContent = `+${nearest.traffic_delay_mins} mins`;
  document.getElementById('comp-nearest-traffic-status').textContent = `${nearest.corridor} (${nearest.traffic_label})`;
  document.getElementById('comp-nearest-wait').textContent = `${nearest.hospital.waiting_time_mins} mins`;
  document.getElementById('comp-nearest-icu').textContent = `${nearest.hospital.icu_beds_available} available (${nearest.hospital.icu_availability})`;
  document.getElementById('comp-nearest-beds').textContent = `${nearest.hospital.available_beds} of ${nearest.hospital.total_beds} (${nearest.bed_avail_pct}%)`;
  document.getElementById('comp-nearest-score').textContent = `${nearest.final_score} / 100`;

  document.getElementById('comp-rec-name').textContent = rec.hospital.name;
  document.getElementById('comp-rec-loc').textContent = rec.hospital.locality;
  document.getElementById('comp-rec-dist').textContent = `${rec.distance_km} km`;
  document.getElementById('comp-rec-time').textContent = `${rec.travel_time_mins} mins`;
  document.getElementById('comp-rec-traffic-delay').textContent = `+${rec.traffic_delay_mins} mins`;
  document.getElementById('comp-rec-traffic-status').textContent = `${rec.corridor} (${rec.traffic_label})`;
  document.getElementById('comp-rec-wait').textContent = `${rec.hospital.waiting_time_mins} mins`;
  document.getElementById('comp-rec-icu').textContent = `${rec.hospital.icu_beds_available} available (${rec.hospital.icu_availability})`;
  document.getElementById('comp-rec-beds').textContent = `${rec.hospital.available_beds} of ${rec.hospital.total_beds} (${rec.bed_avail_pct}%)`;
  document.getElementById('comp-rec-score').textContent = `${rec.final_score} / 100`;

  document.getElementById('comp-explanation-text').textContent = comp.explanation;
}

// Update Full Leaderboard Table (Tab 5) with Traffic Metrics
function updateLeaderboardTable(ranked) {
  const tbody = document.getElementById('hospitals-table-body');
  tbody.innerHTML = '';

  ranked.forEach(item => {
    const h = item.hospital;
    const tr = document.createElement('tr');
    tr.className = (item.rank === 1) ? 'bg-emerald-50/60 font-semibold' : 'hover:bg-slate-50';

    let trafficBadgeClass = 'bg-slate-100 text-slate-800';
    if (item.traffic_level >= 5) trafficBadgeClass = 'bg-rose-100 text-rose-800';
    else if (item.traffic_level === 4) trafficBadgeClass = 'bg-amber-100 text-amber-800';
    else if (item.traffic_level === 3) trafficBadgeClass = 'bg-yellow-100 text-yellow-800';
    else if (item.traffic_level <= 2) trafficBadgeClass = 'bg-emerald-100 text-emerald-800';

    tr.innerHTML = `
      <td class="p-3 font-bold ${item.rank === 1 ? 'text-emerald-700' : 'text-slate-600'}">#${item.rank}</td>
      <td class="p-3 font-medium text-slate-900">
        ${h.name}
        ${item.rank === 1 ? '<span class="ml-1 text-[10px] bg-emerald-600 text-white px-1.5 py-0.5 rounded font-bold uppercase">Best</span>' : ''}
      </td>
      <td class="p-3 text-slate-500">
        <div>${h.locality}</div>
        <div class="text-[10px] text-teal-700 font-medium">${item.corridor}</div>
      </td>
      <td class="p-3">${item.distance_km} km</td>
      <td class="p-3 font-semibold text-slate-900">${item.travel_time_mins} min</td>
      <td class="p-3 text-amber-700 font-bold">+${item.traffic_delay_mins} min</td>
      <td class="p-3">
        <span class="px-2 py-0.5 rounded text-[11px] font-bold ${trafficBadgeClass}">
          Level ${item.traffic_level}: ${item.traffic_label}
        </span>
      </td>
      <td class="p-3">${h.available_beds}/${h.total_beds} <span class="text-slate-400">(${item.bed_avail_pct}%)</span></td>
      <td class="p-3">
        <span class="px-2 py-0.5 rounded text-[11px] font-bold ${
          h.icu_availability === 'High' ? 'bg-emerald-100 text-emerald-800' : 
          h.icu_availability === 'Medium' ? 'bg-amber-100 text-amber-800' : 'bg-rose-100 text-rose-800'
        }">${h.icu_beds_available} beds</span>
      </td>
      <td class="p-3 ${h.waiting_time_mins > 35 ? 'text-rose-600 font-bold' : ''}">${h.waiting_time_mins} min</td>
      <td class="p-3 text-right font-black text-sm text-teal-700">${item.final_score}</td>
    `;
    tbody.appendChild(tr);
  });
}

function filterHospitalsTable() {
  const query = document.getElementById('hospitalSearch').value.toLowerCase();
  const rows = document.querySelectorAll('#hospitals-table-body tr');
  rows.forEach(row => {
    const text = row.textContent.toLowerCase();
    row.style.display = text.includes(query) ? '' : 'none';
  });
}

// Load Model Metrics & Render Feature Importance (Tab 4)
async function loadModelMetrics() {
  try {
    const res = await fetch('/api/model_metrics');
    const metrics = await res.json();

    const rf = metrics.random_forest;
    const xgb = metrics.xgboost;

    document.getElementById('rf-r2').textContent = rf.r2_score;
    document.getElementById('rf-mae').textContent = rf.mae;
    document.getElementById('rf-rmse').textContent = rf.rmse;

    document.getElementById('xgb-r2').textContent = xgb.r2_score;
    document.getElementById('xgb-mae').textContent = xgb.mae;
    document.getElementById('xgb-rmse').textContent = xgb.rmse;

    // Render Chart
    const featureLabels = [
      'Bed Availability %',
      'ICU Availability %',
      'Resource Score',
      'Doctor Index',
      'Emergency Readiness',
      'Waiting Time (mins)',
      'Occupancy Rate',
      'Traffic Congestion',
      'Distance (km)',
      'Is Critical Patient'
    ];

    const featureKeys = [
      'bed_availability_pct',
      'icu_availability_pct',
      'resource_score',
      'doctor_availability_idx',
      'emergency_readiness',
      'waiting_time_mins',
      'occupancy_rate',
      'traffic_congestion_level',
      'distance_km',
      'is_critical_patient'
    ];

    const rfValues = featureKeys.map(k => (rf.feature_importance[k] || 0) * 100);
    const xgbValues = featureKeys.map(k => (xgb.feature_importance[k] || 0) * 100);

    const ctx = document.getElementById('featureImportanceChart').getContext('2d');
    if (featureChart) featureChart.destroy();

    featureChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: featureLabels,
        datasets: [
          {
            label: 'XGBoost Feature Importance (%)',
            data: xgbValues,
            backgroundColor: 'rgba(13, 148, 136, 0.85)',
            borderColor: '#0f766e',
            borderWidth: 1.5,
            borderRadius: 6
          },
          {
            label: 'Random Forest Feature Importance (%)',
            data: rfValues,
            backgroundColor: 'rgba(59, 130, 246, 0.75)',
            borderColor: '#2563eb',
            borderWidth: 1.5,
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'top' },
          tooltip: {
            callbacks: {
              label: (ctx) => `${ctx.dataset.label}: ${ctx.raw.toFixed(2)}%`
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            title: { display: true, text: 'Importance Weight (%)' }
          }
        }
      }
    });

  } catch (err) {
    console.error("Failed to load model metrics", err);
  }
}

// Load Sample Demo Data (Tab 3)
async function loadSampleDemo() {
  try {
    const res = await fetch('/api/sample_demo');
    const demo = await res.json();
    const tbody = document.getElementById('sample-table-body');
    if (!tbody) return;
    tbody.innerHTML = '';

    const params = [
      { key: 'bed_availability', label: 'Bed availability' },
      { key: 'icu_availability', label: 'ICU availability' },
      { key: 'resources', label: 'Resources' },
      { key: 'doctor_availability', label: 'Doctor availability' },
      { key: 'traffic', label: 'Traffic conditions' },
      { key: 'travel_time', label: 'Travel time (with traffic)' },
      { key: 'waiting_time', label: 'Waiting time' },
      { key: 'overall_score', label: 'Overall score (0-100)' }
    ];

    params.forEach(p => {
      const tr = document.createElement('tr');
      const isScore = (p.key === 'overall_score');
      tr.className = isScore ? 'bg-slate-100 font-extrabold text-slate-900 text-sm' : '';

      tr.innerHTML = `
        <td class="p-3 border-b font-medium text-slate-800">${p.label}</td>
        <td class="p-3 border-b bg-slate-50">${demo.hospitals[0][p.key]}</td>
        <td class="p-3 border-b bg-slate-50">${demo.hospitals[1][p.key]}</td>
        <td class="p-3 border-b bg-emerald-50 text-emerald-900 border-l-2 border-r-2 border-emerald-400 font-bold">
          ${demo.hospitals[2][p.key]}
        </td>
      `;
      tbody.appendChild(tr);
    });

  } catch (err) {
    console.error("Failed to load sample demo", err);
  }
}

// Live Telemetry Spike Simulator
async function simulateLiveSpike() {
  const btn = document.getElementById('spikeBtn');
  btn.disabled = true;
  btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Simulating...`;

  try {
    await fetch('/api/simulate_spike', { method: 'POST' });
    await triggerEvaluation();
  } catch (e) {
    console.error("Simulation failed", e);
  } finally {
    btn.disabled = false;
    btn.innerHTML = `<i class="fa-solid fa-bolt"></i> <span class="hidden sm:inline">Simulate Live Surge</span>`;
  }
}
