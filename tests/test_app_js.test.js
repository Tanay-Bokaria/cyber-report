const test = require('node:test');
const assert = require('node:assert');
const path = require('node:path');

// Setup mock browser DOM environment
class MockElement {
  constructor(tag, id = '', className = '') {
    this.tagName = tag.toUpperCase();
    this.id = id;
    this.className = className;
    this._textContent = '';
    this.value = '';
    this.hidden = false;
    this.disabled = false;
    this.type = 'text';
    this.name = '';
    this.selected = false;
    this.dataset = {};
    this.children = [];
    this.listeners = {};
    this.attributes = {};
    this.classList = {
      classes: new Set(className ? className.split(' ') : []),
      toggle: (cls, force) => {
        if (force === undefined) {
          if (this.classList.classes.has(cls)) this.classList.classes.delete(cls);
          else this.classList.classes.add(cls);
        } else if (force) {
          this.classList.classes.add(cls);
        } else {
          this.classList.classes.delete(cls);
        }
      },
      contains: (cls) => this.classList.classes.has(cls)
    };
  }

  get textContent() {
    if (this.children.length === 0) return this._textContent;
    return (this._textContent + ' ' + this.children.map(c => c.textContent).join(' ')).trim();
  }

  set textContent(val) {
    this._textContent = String(val);
  }

  addEventListener(event, fn) {
    if (!this.listeners[event]) this.listeners[event] = [];
    this.listeners[event].push(fn);
  }

  async dispatch(event, eventObj = {}) {
    const list = this.listeners[event] || [];
    for (const fn of list) {
      await fn({
        preventDefault: () => {},
        target: this,
        ...eventObj
      });
    }
  }

  setAttribute(name, val) { this.attributes[name] = val; }
  getAttribute(name) { return this.attributes[name]; }

  append(...nodes) {
    for (const n of nodes) {
      if (typeof n === 'string') {
        const textNode = new MockElement('span');
        textNode.textContent = n;
        this.children.push(textNode);
      } else {
        this.children.push(n);
      }
    }
  }

  replaceChildren(...nodes) {
    this.children = [];
    this._textContent = '';
    this.append(...nodes);
  }

  scrollIntoView() {}
  focus() { this.focused = true; }
  reset() { this.value = ''; }

  querySelector(sel) {
    if (sel.includes('input[name=password]')) return elements['login-password'];
    if (sel.includes('button')) return new MockElement('button');
    return null;
  }

  closest(sel) {
    return this;
  }

  click() {
    return this.dispatch('click');
  }
}

const elements = {};
const ids = [
  'message', 'breadcrumb', 'nav-back-welcome', 'receipt', 'receipt-id', 'receipt-key',
  'download-receipt', 'report-form', 'track-form', 'track-result', 'login-form',
  'admin-content', 'total', 'pending', 'resolved', 'search', 'status-filter',
  'reports', 'refresh', 'logout', 'health'
];

ids.forEach(id => {
  elements[id] = new MockElement('div', id);
});
elements['login-password'] = new MockElement('input', 'login-password');
elements['login-password'].name = 'password';

const views = ['welcome', 'overview', 'report', 'track', 'admin'].map(v => {
  const el = new MockElement('section', v, 'view');
  elements[v] = el;
  return el;
});

const navButtons = ['welcome', 'overview', 'report', 'track', 'admin'].map(v => {
  const btn = new MockElement('button', 'btn-' + v);
  btn.dataset.view = v;
  return btn;
});

const brandLinks = [new MockElement('a', 'brand-link', 'brand')];
const dataViewButtons = [new MockElement('button', 'dv-guest')];
dataViewButtons[0].dataset.view = 'report';

global.document = {
  getElementById: (id) => elements[id] || null,
  querySelectorAll: (sel) => {
    if (sel === '.view') return views;
    if (sel === 'nav button') return navButtons;
    if (sel === 'a.brand') return brandLinks;
    if (sel === '[data-view]') return [...navButtons, ...dataViewButtons];
    return [];
  },
  querySelector: (sel) => {
    if (sel.includes('input[name=password]')) return elements['login-password'];
    return null;
  },
  createElement: (tag) => new MockElement(tag)
};

global.window = global;
global.FormData = class FormData {
  constructor(form) {
    this.data = form.mockFormData || {
      title: 'Phishing Alert',
      description: 'Phishing campaign detected',
      category: 'Phishing',
      severity: 'High',
      indicator: 'https://evil.example.com',
      id: 'TD-9999',
      tracking_key: 'key-9999',
      password: 'admin-password'
    };
  }
};
global.Object.fromEntries = (fd) => fd.data || {};

let blobCreated = false;
global.Blob = class Blob {
  constructor(parts, opts) {
    this.parts = parts;
    this.opts = opts;
    blobCreated = true;
  }
};

let objectUrlCreated = false;
let objectUrlRevoked = false;
global.URL = {
  createObjectURL: () => { objectUrlCreated = true; return 'blob://mock-download'; },
  revokeObjectURL: () => { objectUrlRevoked = true; }
};

// Configurable fetch mock
let mockSessionAuth = false;
let failLogin = false;
let failStatus = false;
let failReports = false;

global.fetch = async (url, opts = {}) => {
  if (url === '/health') {
    return { ok: true, json: async () => ({ status: 'ok', version: '1.0.0' }) };
  }
  if (url === '/api/reports' && (!opts.method || opts.method === 'GET')) {
    if (failReports) return { ok: false, json: async () => ({ error: 'Database unavailable' }) };
    return {
      ok: true,
      json: async () => ({
        reports: [
          { id: 'TD-1001', title: 'Phishing Campaign', description: 'Spear phishing attempt', category: 'Phishing', severity: 'High', indicator: 'http://malicious.test', status: 'Submitted', created_at: '2026-10-21', updated_at: '2026-10-21' },
          { id: 'TD-1002', title: 'Malware Dropper', description: 'Trojan downloader', category: 'Malware', severity: 'Critical', indicator: '', status: 'Resolved', created_at: '2026-10-21', updated_at: '2026-10-21' }
        ]
      })
    };
  }
  if (url === '/api/reports' && opts.method === 'POST') {
    return { ok: true, json: async () => ({ id: 'TD-1003', tracking_key: 'track-key-xyz' }) };
  }
  if (url === '/api/track') {
    return { ok: true, json: async () => ({ id: 'TD-1001', status: 'Submitted', category: 'Phishing', updated_at: '2026-10-21' }) };
  }
  if (url === '/api/session') {
    return { ok: true, json: async () => ({ authenticated: mockSessionAuth, csrf: 'mock-csrf' }) };
  }
  if (url === '/api/login') {
    if (failLogin) {
      return { ok: false, json: async () => ({ error: 'Incorrect administrator password.' }) };
    }
    mockSessionAuth = true;
    return { ok: true, json: async () => ({ csrf: 'csrf-admin-session' }) };
  }
  if (url.includes('/status')) {
    if (failStatus) return { ok: false, json: async () => ({ error: 'Status update failed' }) };
    return { ok: true, json: async () => ({ ok: true }) };
  }
  if (url === '/api/logout') {
    mockSessionAuth = false;
    return { ok: true, json: async () => ({ ok: true }) };
  }
  return { ok: true, json: async () => ({}) };
};

// Require web/app.js to execute initialization
require(path.resolve('web/app.js'));

// === BEHAVIOURAL TESTS ===

test('1. Initial landing state is Welcome view', () => {
  assert.strictEqual(elements['welcome'].hidden, false);
  assert.strictEqual(elements['breadcrumb'].textContent, 'Welcome');
  assert.strictEqual(elements['nav-back-welcome'].hidden, true);
});

test('2. Navigation switching views via data-view buttons', async () => {
  await dataViewButtons[0].click();
  assert.strictEqual(elements['report'].hidden, false);
  assert.strictEqual(elements['breadcrumb'].textContent, 'Report an incident');
  assert.strictEqual(elements['nav-back-welcome'].hidden, false);

  await navButtons[1].click();
  assert.strictEqual(elements['overview'].hidden, false);
  assert.strictEqual(elements['breadcrumb'].textContent, 'Overview');

  await navButtons[3].click();
  assert.strictEqual(elements['track'].hidden, false);
  assert.strictEqual(elements['breadcrumb'].textContent, 'Track a report');

  await brandLinks[0].click();
  assert.strictEqual(elements['welcome'].hidden, false);
  assert.strictEqual(elements['breadcrumb'].textContent, 'Welcome');
});

test('3. Incident report submission and receipt download flow', async () => {
  elements['report-form'].mockFormData = {
    title: 'Credential Harvester',
    description: 'Fake login portal targeting students',
    category: 'Phishing',
    severity: 'High',
    indicator: 'https://login-fake.edu'
  };

  await elements['report-form'].dispatch('submit');
  assert.strictEqual(elements['receipt'].hidden, false);
  assert.strictEqual(elements['receipt-id'].value, 'TD-1003');
  assert.strictEqual(elements['receipt-key'].value, 'track-key-xyz');
  assert.match(elements['message'].textContent, /Your report was saved/);

  await elements['download-receipt'].click();
  assert.strictEqual(blobCreated, true);
  assert.strictEqual(objectUrlCreated, true);
  assert.strictEqual(objectUrlRevoked, true);
});

test('4. Track report status lookup flow', async () => {
  elements['track-form'].mockFormData = {
    id: 'TD-1001',
    tracking_key: 'valid-tracking-key'
  };

  await elements['track-form'].dispatch('submit');
  assert.strictEqual(elements['track-result'].hidden, false);
  assert.strictEqual(elements['track-result'].children.length, 4);
  assert.match(elements['track-result'].children[0].textContent, /Reference: TD-1001/);
  assert.match(elements['track-result'].children[1].textContent, /Status: Submitted/);
});

test('5. Admin authentication failure handling', async () => {
  failLogin = true;
  elements['login-form'].mockFormData = { password: 'wrong-password' };
  
  await elements['login-form'].dispatch('submit');
  assert.strictEqual(elements['message'].hidden, false);
  assert.match(elements['message'].textContent, /Incorrect administrator password/);
  assert.strictEqual(elements['login-password'].value, '');
});

test('6. Admin authentication success, session refresh, and incident list render', async () => {
  failLogin = false;
  elements['status-filter'].value = 'All statuses';
  elements['search'].value = '';
  elements['login-form'].mockFormData = { password: 'correct-password' };
  
  await elements['login-form'].dispatch('submit');
  assert.strictEqual(elements['login-form'].hidden, true);
  assert.strictEqual(elements['admin-content'].hidden, false);
  assert.strictEqual(String(elements['total'].textContent), '2');
  assert.strictEqual(String(elements['pending'].textContent), '1');
  assert.strictEqual(String(elements['resolved'].textContent), '1');
  assert.strictEqual(elements['reports'].children.length, 2);
});

test('7. Search filtering and status filtering in incident dashboard', async () => {
  elements['search'].value = 'phishing';
  elements['status-filter'].value = 'All statuses';
  await elements['search'].dispatch('input');
  assert.strictEqual(elements['reports'].children.length, 1);
  assert.match(elements['reports'].children[0].textContent, /TD-1001/);

  elements['search'].value = 'nonexistent-cve';
  await elements['search'].dispatch('input');
  assert.strictEqual(elements['reports'].children.length, 1);
  assert.match(elements['reports'].children[0].textContent, /No reports match this view/);

  elements['search'].value = '';
  elements['status-filter'].value = 'Resolved';
  await elements['status-filter'].dispatch('change');
  assert.strictEqual(elements['reports'].children.length, 1);
  assert.match(elements['reports'].children[0].textContent, /TD-1002/);

  elements['search'].value = '';
  elements['status-filter'].value = 'All statuses';
  await elements['status-filter'].dispatch('change');
  assert.strictEqual(elements['reports'].children.length, 2);
});

test('8. Report status update action and audit reload', async () => {
  const firstCard = elements['reports'].children[0];
  const select = firstCard.children.find(c => c.tagName === 'SELECT');
  const updateBtn = firstCard.children.find(c => c.tagName === 'BUTTON');
  
  assert.ok(select, 'Select dropdown found in report card');
  assert.ok(updateBtn, 'Update button found in report card');

  select.value = 'Under review';
  await updateBtn.click();
  assert.match(elements['message'].textContent, /Report status updated/);

  failStatus = true;
  await updateBtn.click();
  assert.match(elements['message'].textContent, /Status update failed/);
  failStatus = false;
});

test('9. Admin refresh button and report reload error handling', async () => {
  elements['search'].value = '';
  elements['status-filter'].value = 'All statuses';
  await elements['refresh'].click();
  assert.strictEqual(elements['reports'].children.length, 2);

  failReports = true;
  await elements['refresh'].click();
  assert.match(elements['message'].textContent, /Database unavailable/);
  failReports = false;
});

test('10. Admin logout and transition back to Welcome', async () => {
  await elements['logout'].click();
  assert.strictEqual(elements['welcome'].hidden, false);
  assert.strictEqual(elements['breadcrumb'].textContent, 'Welcome');
  assert.match(elements['message'].textContent, /signed out/);
});

test('11. Navigating to Admin view triggers session refresh', async () => {
  await navButtons[4].click();
  assert.strictEqual(elements['admin'].hidden, false);
  assert.strictEqual(elements['breadcrumb'].textContent, 'Review dashboard');
});
