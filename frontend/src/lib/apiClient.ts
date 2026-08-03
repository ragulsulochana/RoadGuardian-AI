const API_BASE = 'http://localhost:8000/api/v1';

export class ApiClient {
  private static getHeaders(token?: string) {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    };
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
    return headers;
  }

  // Auth APIs
  static async loginCitizen(payload: any) {
    const res = await fetch(`${API_BASE}/auth/login/citizen`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error('Citizen login failed');
    return res.json();
  }

  static async loginEngineer(payload: any) {
    const res = await fetch(`${API_BASE}/auth/login/engineer`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error('Engineer login failed');
    return res.json();
  }

  static async loginAdmin(payload: any) {
    const res = await fetch(`${API_BASE}/auth/login/admin`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error('Admin login failed');
    return res.json();
  }

  static async registerCitizen(payload: any) {
    const res = await fetch(`${API_BASE}/auth/register/citizen`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error('Citizen registration failed');
    return res.json();
  }

  // Reports & Complaints APIs
  static async createReport(payload: any) {
    const res = await fetch(`${API_BASE}/reports`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error('Failed to submit report');
    return res.json();
  }

  static async trackReport(trackingCode: string) {
    const res = await fetch(`${API_BASE}/reports/track/${trackingCode}`);
    if (!res.ok) throw new Error('Report tracking code not found');
    return res.json();
  }

  static async getReportTimeline(trackingCode: string) {
    const res = await fetch(`${API_BASE}/reports/track/${trackingCode}/timeline`);
    if (!res.ok) throw new Error('Report timeline not found');
    return res.json();
  }

  static async listReports(page = 1, pageSize = 20) {
    const res = await fetch(`${API_BASE}/reports?page=${page}&page_size=${pageSize}`);
    if (!res.ok) throw new Error('Failed to fetch reports');
    return res.json();
  }

  // Analytics APIs
  static async getDashboardOverview() {
    const res = await fetch(`${API_BASE}/analytics/dashboard/overview`);
    if (!res.ok) throw new Error('Failed to fetch dashboard overview');
    return res.json();
  }

  static async getFullAnalyticsDashboard() {
    const res = await fetch(`${API_BASE}/analytics/dashboard/full`);
    if (!res.ok) throw new Error('Failed to fetch full analytics dashboard');
    return res.json();
  }

  // Geo APIs
  static async getLeafletGeoJSON() {
    const res = await fetch(`${API_BASE}/geo/leaflet-geojson`);
    if (!res.ok) throw new Error('Failed to fetch map GeoJSON');
    return res.json();
  }

  // Tickets APIs
  static async listTickets(page = 1, pageSize = 20) {
    const res = await fetch(`${API_BASE}/tickets?page=${page}&page_size=${pageSize}`);
    if (!res.ok) throw new Error('Failed to fetch tickets');
    return res.json();
  }

  // Budget APIs
  static async getBudgetOverview() {
    const res = await fetch(`${API_BASE}/budget/overview`);
    if (!res.ok) throw new Error('Failed to fetch budget overview');
    return res.json();
  }
}
