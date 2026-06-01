let clients = [], services = [], employees = [], reservations = [];
async function api(url, options = {}) {
  const res = await fetch(url, { headers: { 'Content-Type': 'application/json' }, ...options });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
function option(item) { return `<option value="${item.id}">${item.first_name ? item.first_name + ' ' + item.last_name : item.name}</option>`; }
async function loadAll() {
  clients = await api('/api/clients');
  services = await api('/api/services');
  employees = await api('/api/employees');
  reservations = await api('/api/reservations');
  document.getElementById('clientSelect').innerHTML = clients.map(option).join('');
  document.getElementById('serviceSelect').innerHTML = services.map(option).join('');
  document.getElementById('employeeSelect').innerHTML = employees.map(option).join('');
  renderReservations();
}
function renderReservations() {
  const tbody = document.getElementById('reservationRows');
  tbody.innerHTML = reservations.map(r => {
    const c = clients.find(x => x.id === r.details.client_id) || {};
    const s = services.find(x => x.id === r.details.service_id) || {};
    const e = employees.find(x => x.id === r.details.employee_id) || {};
    return `<tr><td>${r.id}</td><td>${c.first_name || ''} ${c.last_name || ''}</td><td>${s.name || ''}</td><td>${e.first_name || ''} ${e.last_name || ''}</td><td>${r.details.visit_datetime}</td><td>${r.status}</td><td><button class="btn btn-sm btn-warning" onclick="setStatus(${r.id}, 'potwierdzona')">Potwierdź</button> <button class="btn btn-sm btn-danger" onclick="deleteReservation(${r.id})">Usuń</button></td></tr>`;
  }).join('');
}
document.getElementById('clientForm').addEventListener('submit', async e => {
  e.preventDefault(); const f = new FormData(e.target);
  await api('/api/clients', { method: 'POST', body: JSON.stringify({ first_name: f.get('first_name'), last_name: f.get('last_name'), email: f.get('email'), phone: f.get('phone'), address: { city: f.get('city'), street: f.get('street'), postal_code: f.get('postal_code') } }) });
  e.target.reset(); await loadAll();
});
document.getElementById('reservationForm').addEventListener('submit', async e => {
  e.preventDefault(); const f = new FormData(e.target);
  await api('/api/reservations', { method: 'POST', body: JSON.stringify({ details: { client_id: Number(f.get('client_id')), service_id: Number(f.get('service_id')), employee_id: Number(f.get('employee_id')), visit_datetime: f.get('visit_datetime'), notes: f.get('notes') } }) });
  e.target.reset(); await loadAll();
});
async function setStatus(id, status) { await api(`/api/reservations/${id}/status?status=${status}`, { method: 'PUT' }); await loadAll(); }
async function deleteReservation(id) { await api(`/api/reservations/${id}`, { method: 'DELETE' }); await loadAll(); }
loadAll();
