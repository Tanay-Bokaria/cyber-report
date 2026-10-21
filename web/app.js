'use strict';
let csrf = '', allReports = [], receipt = null;
const $ = id => document.getElementById(id);

function message(text, error = false) {
  $('message').textContent = text;
  $('message').className = error ? 'error' : '';
  $('message').hidden = false;
}

async function api(path, data) {
  const response = await fetch(path, data === undefined ? {} : {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf },
    body: JSON.stringify(data)
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'Request failed.');
  return result;
}

function show(view) {
  const views = ['welcome', 'overview', 'report', 'track', 'admin'];
  if (!views.includes(view)) view = 'welcome';
  document.querySelectorAll('.view').forEach(section => {
    section.hidden = section.id !== view;
  });
  document.querySelectorAll('nav button').forEach(button => {
    button.classList.toggle('active', button.dataset.view === view);
  });
  const labels = {
    welcome: 'Welcome',
    overview: 'Overview',
    report: 'Report an incident',
    track: 'Track a report',
    admin: 'Review dashboard'
  };
  $('breadcrumb').textContent = labels[view] || 'Welcome';
  
  if ($('nav-back-welcome')) {
    $('nav-back-welcome').hidden = (view === 'welcome');
  }

  $('message').hidden = true;
  if (view === 'admin') {
    refreshSession().catch(error => message(error.message, true));
    const passInput = document.querySelector('#login-form input[name=password]');
    if (passInput && !passInput.closest('form').hidden) {
      setTimeout(() => passInput.focus(), 60);
    }
  }
}

// Brand link navigation back to welcome
document.querySelectorAll('a.brand').forEach(a => {
  a.addEventListener('click', event => {
    event.preventDefault();
    show('welcome');
  });
});

document.querySelectorAll('[data-view]').forEach(button => {
  button.addEventListener('click', () => show(button.dataset.view));
});

function formData(form) { return Object.fromEntries(new FormData(form)); }

function onSubmit(id, handler) {
  $(id).addEventListener('submit', async event => {
    event.preventDefault();
    const button = event.target.querySelector('button[type=submit],button');
    if (button) button.disabled = true;
    try {
      await handler(event.target);
    } catch(error) {
      message(error.message, true);
    } finally {
      if (button) button.disabled = false;
    }
  });
}

onSubmit('report-form', async form => {
  receipt = await api('/api/reports', formData(form));
  $('receipt-id').value = receipt.id;
  $('receipt-key').value = receipt.tracking_key;
  $('receipt').hidden = false;
  form.reset();
  message('Your report was saved. Download your private tracking receipt.');
  $('receipt').scrollIntoView({ behavior: 'smooth', block: 'center' });
});

$('download-receipt').addEventListener('click', () => {
  if (!receipt) return;
  const blob = new Blob([
    `ThreatDesk private tracking receipt\nReference: ${receipt.id}\nTracking key: ${receipt.tracking_key}\nKeep this file private.\n`
  ], { type: 'text/plain' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `${receipt.id}.txt`;
  a.click();
  URL.revokeObjectURL(a.href);
});

onSubmit('track-form', async form => {
  $('track-result').hidden = true;
  const result = await api('/api/track', formData(form));
  $('track-result').replaceChildren();
  for (const [label, value] of [
    ['Reference', result.id],
    ['Status', result.status],
    ['Category', result.category],
    ['Last updated', result.updated_at]
  ]) {
    const p = document.createElement('p');
    p.textContent = `${label}: ${value}`;
    $('track-result').append(p);
  }
  $('track-result').hidden = false;
  $('message').hidden = true;
});

onSubmit('login-form', async form => {
  try {
    const result = await api('/api/login', formData(form));
    csrf = result.csrf;
    form.reset();
    await refreshSession();
    message('Signed in as administrator.');
  } catch (error) {
    message(error.message || 'Incorrect administrator password.', true);
    const passInput = form.querySelector('input[name=password]');
    if (passInput) {
      passInput.value = '';
      passInput.focus();
    }
  }
});

async function refreshSession() {
  const result = await api('/api/session');
  csrf = result.csrf || '';
  $('login-form').hidden = result.authenticated;
  $('admin-content').hidden = !result.authenticated;
  if (result.authenticated) {
    await loadReports();
  }
}

async function loadReports() {
  const result = await api('/api/reports');
  allReports = result.reports;
  $('total').textContent = allReports.length;
  $('pending').textContent = allReports.filter(r => r.status === 'Submitted').length;
  $('resolved').textContent = allReports.filter(r => r.status === 'Resolved').length;
  renderReports();
}

function node(tag, text, cls) {
  const el = document.createElement(tag);
  if (text) el.textContent = text;
  if (cls) el.className = cls;
  return el;
}

function renderReports() {
  const query = $('search').value.toLowerCase();
  const status = $('status-filter').value;
  const reports = allReports.filter(r => (r.title + ' ' + r.id).toLowerCase().includes(query) && (status === 'All statuses' || r.status === status));
  $('reports').replaceChildren();
  if (!reports.length) {
    $('reports').append(node('p', 'No reports match this view.', 'muted'));
  }
  for (const report of reports) {
    const card = node('article', '', 'report-card');
    const top = node('div', '', 'report-top');
    top.append(node('span', report.id, 'report-meta'), node('span', `${report.category} \u00B7 ${report.severity}`, 'badge'));
    card.append(top, node('h3', report.title), node('p', report.description));
    if (report.indicator) card.append(node('p', 'Indicator (plain text): ' + report.indicator, 'muted'));
    card.append(node('p', 'Created ' + report.created_at + ' \u00B7 Updated ' + report.updated_at, 'report-meta'));
    const select = document.createElement('select');
    select.setAttribute('aria-label', 'Status for ' + report.id);
    for (const value of ['Submitted', 'Under review', 'Resolved', 'Rejected']) {
      const option = node('option', value);
      option.value = value;
      option.selected = report.status === value;
      select.append(option);
    }
    const save = node('button', 'Update status', 'secondary');
    save.type = 'button';
    save.addEventListener('click', async () => {
      save.disabled = true;
      try {
        await api(`/api/reports/${report.id}/status`, { status: select.value });
        await loadReports();
        message('Report status updated.');
      } catch (error) {
        message(error.message, true);
      } finally {
        save.disabled = false;
      }
    });
    card.append(select, save);
    $('reports').append(card);
  }
}

$('search').addEventListener('input', renderReports);
$('status-filter').addEventListener('change', renderReports);
$('refresh').addEventListener('click', () => loadReports().catch(error => message(error.message, true)));

$('logout').addEventListener('click', async () => {
  try {
    await api('/api/logout', {});
    allReports = [];
    $('reports').replaceChildren();
    csrf = '';
    await refreshSession();
    show('welcome');
    message('You have signed out. Welcome back to ThreatDesk.');
  } catch (error) {
    message(error.message, true);
  }
});

api('/health').then(() => {
  $('health').textContent = '\u25CF Service online';
}).catch(() => {
  $('health').textContent = 'Service unavailable';
});

// Initial entry view is the Welcome screen
show('welcome');
