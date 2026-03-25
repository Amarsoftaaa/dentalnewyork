// ── State ──────────────────────────────────────────────────────────────────
const state = {
  services: [],
  serviceId: null,
  serviceName: '',
  serviceDuration: 0,
  dentistId: null,
  dentistName: '',
  date: null,
  slot: null,   // { start, end, label }
  currentStep: 1,
};

// ── Utilities ──────────────────────────────────────────────────────────────
function formatTime(t) {
  const [h, m] = t.split(':');
  const hour = parseInt(h);
  const ampm = hour >= 12 ? 'PM' : 'AM';
  const h12 = hour % 12 || 12;
  return `${h12}:${m} ${ampm}`;
}

function formatDate(d) {
  return new Date(d + 'T00:00:00').toLocaleDateString('en-US', {
    weekday: 'long', year: 'numeric', month: 'long', day: 'numeric',
  });
}

function getTodayStr() {
  return new Date().toISOString().split('T')[0];
}

// ── Step navigation ────────────────────────────────────────────────────────
function goToStep(n) {
  document.querySelectorAll('.book-step').forEach(el => el.classList.remove('active'));
  document.getElementById(`panel-${n}`).classList.add('active');

  document.querySelectorAll('.step-item').forEach((el, i) => {
    const stepN = i + 1; // steps 1-4, connector elements are in between
  });

  // Update sidebar
  for (let i = 1; i <= 4; i++) {
    const nav = document.getElementById(`step-nav-${i}`);
    if (!nav) continue;
    nav.classList.remove('active', 'done', 'step-item--locked');
    const num = nav.querySelector('.step-num');
    if (i < n) {
      nav.classList.add('done');
      num.innerHTML = `<svg width="14" height="14" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"/></svg>`;
    } else if (i === n) {
      nav.classList.add('active');
      num.textContent = i;
    } else {
      nav.classList.add('step-item--locked');
      num.textContent = i;
    }
  }

  state.currentStep = n;
}

// ── Step 1: Services ───────────────────────────────────────────────────────
let allServices = [];

async function loadServices() {
  const res = await fetch('/api/services');
  allServices = await res.json();
  state.services = allServices;

  // Check URL param
  const params = new URLSearchParams(window.location.search);
  const preselect = params.get('service');

  renderServicePicker(allServices);

  if (preselect) {
    const svc = allServices.find(s => String(s.id) === preselect);
    if (svc) selectService(svc);
  }
}

function renderServicePicker(services) {
  const grid = document.getElementById('service-picker');
  if (!services.length) {
    grid.innerHTML = '<p style="color:#64748b;grid-column:1/-1">No services found.</p>';
    return;
  }
  grid.innerHTML = services.map(s => `
    <button class="pick-card ${state.serviceId === s.id ? 'selected' : ''}" onclick="selectService(${JSON.stringify(s).replace(/"/g, '&quot;')})">
      <div class="pick-card__icon">
        <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"/>
        </svg>
      </div>
      <div class="pick-card__name">${s.name}</div>
      <div class="pick-card__meta">${s.duration_minutes} min &bull; ${parseFloat(s.price) === 0 ? 'Free' : '$' + parseFloat(s.price).toFixed(0)}</div>
    </button>
  `).join('');
}

function selectService(svcObj) {
  // svcObj may be a stringified object from onclick — ensure it's parsed
  const svc = typeof svcObj === 'string' ? JSON.parse(svcObj) : svcObj;
  state.serviceId = svc.id;
  state.serviceName = svc.name;
  state.serviceDuration = svc.duration_minutes;
  document.getElementById('step-sub-1').textContent = svc.name;

  // Reset downstream
  state.dentistId = null; state.dentistName = '';
  state.date = null; state.slot = null;

  renderServicePicker(
    document.querySelector('.filter-tab.active')?.dataset.cat === 'all'
      ? allServices
      : allServices.filter(s => s.category === document.querySelector('.filter-tab.active')?.dataset.cat)
  );

  loadDentists();
  goToStep(2);
}

// Category filter in step 1
document.getElementById('svc-filter')?.addEventListener('click', e => {
  const btn = e.target.closest('.filter-tab');
  if (!btn) return;
  document.querySelectorAll('#svc-filter .filter-tab').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  const cat = btn.dataset.cat;
  renderServicePicker(cat === 'all' ? allServices : allServices.filter(s => s.category === cat));
});

// ── Step 2: Dentists ───────────────────────────────────────────────────────
async function loadDentists() {
  const grid = document.getElementById('dentist-picker');
  grid.innerHTML = '<div class="skeleton-card skeleton-card--sm"></div><div class="skeleton-card skeleton-card--sm"></div>';

  const res = await fetch(`/api/dentists?service_id=${state.serviceId}`);
  const dentists = await res.json();

  if (!dentists.length) {
    grid.innerHTML = '<p style="color:#64748b">No dentists available for this service.</p>';
    return;
  }

  grid.innerHTML = dentists.map(d => `
    <button class="pick-card" onclick="selectDentist(${d.id}, '${d.full_name.replace(/'/g, "\\'")}')">
      <div class="pick-card__icon">
        <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/>
        </svg>
      </div>
      <div class="pick-card__name">${d.full_name}</div>
      <div class="pick-card__meta">${d.title || ''}</div>
    </button>
  `).join('');
}

function selectDentist(id, name) {
  state.dentistId = id;
  state.dentistName = name;
  document.getElementById('step-sub-2').textContent = name;

  // Reset downstream
  state.date = null; state.slot = null;

  // Update visual
  document.querySelectorAll('#dentist-picker .pick-card').forEach(c => c.classList.remove('selected'));
  event?.target?.closest('.pick-card')?.classList.add('selected');

  // Setup date picker
  const dp = document.getElementById('date-picker');
  dp.min = getTodayStr();
  dp.value = '';
  document.getElementById('slots-container').innerHTML = '<p class="slots-hint">Select a date to see available times.</p>';

  goToStep(3);
}

// ── Step 3: Date & Slots ───────────────────────────────────────────────────
document.getElementById('date-picker')?.addEventListener('change', async function () {
  state.date = this.value;
  state.slot = null;
  document.getElementById('step-sub-3').textContent = formatDate(this.value).split(',')[0];

  const container = document.getElementById('slots-container');
  container.innerHTML = '<p class="slots-loading">Loading available times…</p>';

  try {
    const res = await fetch(
      `/api/availability?dentist_id=${state.dentistId}&service_id=${state.serviceId}&date=${state.date}`
    );
    const data = await res.json();

    if (!data.slots.length) {
      container.innerHTML = '<p class="no-slots">No available times on this date. Please choose another day.</p>';
      return;
    }

    container.innerHTML = data.slots.map(slot => `
      <button class="slot-btn" data-start="${slot.start}" data-end="${slot.end}" data-label="${slot.label}" onclick="selectSlot(this)">
        ${slot.label}
      </button>
    `).join('');
  } catch (e) {
    container.innerHTML = '<p class="no-slots">Failed to load slots. Please try again.</p>';
  }
});

function selectSlot(btn) {
  document.querySelectorAll('.slot-btn').forEach(b => b.classList.remove('selected'));
  btn.classList.add('selected');

  state.slot = {
    start: btn.dataset.start,
    end:   btn.dataset.end,
    label: btn.dataset.label,
  };
  document.getElementById('step-sub-3').textContent = `${formatDate(state.date).split(',')[0]} at ${state.slot.label}`;

  // Short delay for UX satisfaction, then advance
  setTimeout(() => buildSummaryAndGoStep4(), 400);
}

// ── Step 4: Patient Info ───────────────────────────────────────────────────
function buildSummaryAndGoStep4() {
  const summary = document.getElementById('booking-summary');
  summary.innerHTML = `
    <div class="summary-row"><span>Service</span><strong>${state.serviceName}</strong></div>
    <div class="summary-row"><span>Doctor</span><strong>${state.dentistName}</strong></div>
    <div class="summary-row"><span>Date</span><strong>${formatDate(state.date)}</strong></div>
    <div class="summary-row"><span>Time</span><strong>${state.slot.label}</strong></div>
    <div class="summary-row"><span>Duration</span><strong>${state.serviceDuration} minutes</strong></div>
  `;
  goToStep(4);
}

// ── Form submission ────────────────────────────────────────────────────────
document.getElementById('booking-form')?.addEventListener('submit', async function (e) {
  e.preventDefault();

  const name   = document.getElementById('patient_name').value.trim();
  const email  = document.getElementById('patient_email').value.trim();
  const phone  = document.getElementById('patient_phone').value.trim();
  const notes  = document.getElementById('notes').value.trim();
  const errDiv = document.getElementById('form-error');
  const btn    = document.getElementById('submit-btn');

  // Basic validation
  let valid = true;
  if (!name)  { document.getElementById('err-name').textContent = 'Name is required.'; valid = false; } else { document.getElementById('err-name').textContent = ''; }
  if (!email) { document.getElementById('err-email').textContent = 'Email is required.'; valid = false; } else { document.getElementById('err-email').textContent = ''; }
  if (!valid) return;

  btn.disabled = true;
  btn.textContent = 'Booking…';
  errDiv.style.display = 'none';

  try {
    const res = await fetch('/api/bookings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        service_id:       state.serviceId,
        dentist_id:       state.dentistId,
        patient_name:     name,
        patient_email:    email,
        patient_phone:    phone || null,
        notes:            notes || null,
        appointment_date: state.date,
        start_time:       state.slot.start,
      }),
    });

    const data = await res.json();

    if (!res.ok) {
      errDiv.textContent = data.detail || 'Booking failed. Please try again.';
      errDiv.style.display = 'block';
      btn.disabled = false;
      btn.textContent = 'Confirm Booking';
      return;
    }

    // Success
    document.getElementById('success-details').innerHTML = `
      <div class="summary-row"><span>Service</span><strong>${state.serviceName}</strong></div>
      <div class="summary-row"><span>Doctor</span><strong>${state.dentistName}</strong></div>
      <div class="summary-row"><span>Date</span><strong>${formatDate(state.date)}</strong></div>
      <div class="summary-row"><span>Time</span><strong>${state.slot.label}</strong></div>
      <div class="summary-row"><span>Confirmation sent to</span><strong>${email}</strong></div>
    `;

    document.querySelectorAll('.book-step').forEach(el => el.classList.remove('active'));
    document.getElementById('panel-success').classList.add('active');

  } catch (err) {
    errDiv.textContent = 'Network error. Please try again.';
    errDiv.style.display = 'block';
    btn.disabled = false;
    btn.textContent = 'Confirm Booking';
  }
});

// ── Init ───────────────────────────────────────────────────────────────────
loadServices();
goToStep(1);
