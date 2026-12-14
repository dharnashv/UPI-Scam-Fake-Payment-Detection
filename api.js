/**
 * UPI Shield - REST API Client
 */

const API_BASE = '/api';

class ApiService {
  static getToken() {
    return localStorage.getItem('upishield_token');
  }

  static setToken(token) {
    if (token) {
      localStorage.setItem('upishield_token', token);
    } else {
      localStorage.removeItem('upishield_token');
    }
  }

  static getCurrentUser() {
    const userJson = localStorage.getItem('upishield_user');
    return userJson ? JSON.parse(userJson) : null;
  }

  static setCurrentUser(user) {
    if (user) {
      localStorage.setItem('upishield_user', JSON.stringify(user));
    } else {
      localStorage.removeItem('upishield_user');
    }
  }

  static getHeaders(isMultipart = false) {
    const headers = {};
    const token = this.getToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
    if (!isMultipart) {
      headers['Content-Type'] = 'application/json';
    }
    return headers;
  }

  static async request(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const headers = this.getHeaders(options.isMultipart);

    const config = {
      method: options.method || 'GET',
      headers: { ...headers, ...(options.headers || {}) }
    };

    if (options.body) {
      config.body = options.isMultipart ? options.body : JSON.stringify(options.body);
    }

    try {
      const response = await fetch(url, config);
      const data = await response.json().catch(() => ({}));
      
      if (!response.ok) {
        throw new Error(data.detail || `Server error (${response.status})`);
      }
      return data;
    } catch (error) {
      console.error(`API Error on ${endpoint}:`, error);
      throw error;
    }
  }

  // --- Auth APIs ---
  static login(credentials) {
    return this.request('/auth/login', { method: 'POST', body: credentials });
  }

  static register(userData) {
    return this.request('/auth/register', { method: 'POST', body: userData });
  }

  static getProfile() {
    return this.request('/auth/me');
  }

  // --- Scanner APIs ---
  static uploadScreenshot(formData) {
    return this.request('/scan/upload', {
      method: 'POST',
      body: formData,
      isMultipart: true
    });
  }

  static manualAnalyze(payload) {
    return this.request('/scan/manual-analyze', { method: 'POST', body: payload });
  }

  static getSamples() {
    return this.request('/scan/samples');
  }

  // --- QR APIs ---
  static analyzeQR(payload) {
    return this.request('/qr/analyze', { method: 'POST', body: { qr_payload: payload } });
  }

  // --- Lookup APIs ---
  static lookupIdentifier(query) {
    return this.request(`/lookup/search?query=${encodeURIComponent(query)}`);
  }

  // --- Reports APIs ---
  static submitReport(reportData) {
    return this.request('/reports/submit', { method: 'POST', body: reportData });
  }

  static getRecentReports() {
    return this.request('/reports/recent');
  }

  // --- History APIs ---
  static getHistory(riskFilter = '', search = '') {
    let url = '/history?';
    if (riskFilter) url += `risk_filter=${encodeURIComponent(riskFilter)}&`;
    if (search) url += `search=${encodeURIComponent(search)}&`;
    return this.request(url);
  }

  static deleteHistoryItem(id) {
    return this.request(`/history/${id}`, { method: 'DELETE' });
  }

  // --- Quiz APIs ---
  static getQuizQuestions() {
    return this.request('/quiz/questions');
  }

  static evaluateQuiz(answers) {
    return this.request('/quiz/evaluate', { method: 'POST', body: { answers } });
  }

  // --- Admin APIs ---
  static getAdminStats() {
    return this.request('/admin/stats');
  }

  static getBlacklists() {
    return this.request('/admin/blacklists');
  }

  static addBlacklist(data) {
    return this.request('/admin/blacklists', { method: 'POST', body: data });
  }

  static deleteBlacklist(id) {
    return this.request(`/admin/blacklists/${id}`, { method: 'DELETE' });
  }

  static getUsers() {
    return this.request('/admin/users');
  }
}
