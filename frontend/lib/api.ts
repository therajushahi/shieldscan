const API_BASE = process.env.NEXT_PUBLIC_API_URL || "";

interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

class ApiClient {
  private accessToken: string | null = null;
  private refreshToken: string | null = null;

  constructor() {
    if (typeof window !== "undefined") {
      this.accessToken = localStorage.getItem("access_token");
      this.refreshToken = localStorage.getItem("refresh_token");
    }
  }

  setTokens(tokens: TokenPair) {
    this.accessToken = tokens.access_token;
    this.refreshToken = tokens.refresh_token;
    if (typeof window !== "undefined") {
      localStorage.setItem("access_token", tokens.access_token);
      localStorage.setItem("refresh_token", tokens.refresh_token);
    }
  }

  clearTokens() {
    this.accessToken = null;
    this.refreshToken = null;
    if (typeof window !== "undefined") {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
    }
  }

  isAuthenticated(): boolean {
    return !!this.accessToken;
  }

  private async request<T>(
    path: string,
    options: RequestInit = {}
  ): Promise<T> {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(options.headers as Record<string, string>),
    };

    if (this.accessToken) {
      headers["Authorization"] = `Bearer ${this.accessToken}`;
    }

    const response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
    });

    // Auto-refresh on 401
    if (response.status === 401 && this.refreshToken) {
      const refreshed = await this.refreshAccessToken();
      if (refreshed) {
        headers["Authorization"] = `Bearer ${this.accessToken}`;
        const retryResponse = await fetch(`${API_BASE}${path}`, {
          ...options,
          headers,
        });
        if (!retryResponse.ok) {
          throw new ApiError(retryResponse.status, await retryResponse.text());
        }
        return retryResponse.json();
      } else {
        this.clearTokens();
        if (typeof window !== "undefined") {
          window.location.href = "/login";
        }
        throw new ApiError(401, "Session expired");
      }
    }

    if (!response.ok) {
      let detail = "";
      try {
        const body = await response.json();
        detail = body.detail || JSON.stringify(body);
      } catch {
        detail = await response.text();
      }
      throw new ApiError(response.status, detail);
    }

    if (response.status === 204) {
      return undefined as T;
    }

    return response.json();
  }

  private async refreshAccessToken(): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE}/api/v1/auth/refresh`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: this.refreshToken }),
      });

      if (!response.ok) return false;

      const tokens: TokenPair = await response.json();
      this.setTokens(tokens);
      return true;
    } catch {
      return false;
    }
  }

  // Auth endpoints
  async register(email: string, password: string, fullName?: string) {
    return this.request<{ id: string; email: string }>("/api/v1/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password, full_name: fullName }),
    });
  }

  async login(email: string, password: string) {
    const tokens = await this.request<TokenPair>("/api/v1/auth/login/json", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    this.setTokens(tokens);
    return tokens;
  }

  async logout() {
    try {
      await this.request("/api/v1/auth/logout", { method: "POST" });
    } finally {
      this.clearTokens();
    }
  }

  // Scan endpoints
  async createScan(targetUrl: string) {
    return this.request<ScanResponse>("/api/v1/scans", {
      method: "POST",
      body: JSON.stringify({ target_url: targetUrl }),
    });
  }

  async listScans(skip = 0, limit = 20) {
    return this.request<ScanResponse[]>(
      `/api/v1/scans?skip=${skip}&limit=${limit}`
    );
  }

  async getScan(scanId: string) {
    return this.request<ScanDetailResponse>(`/api/v1/scans/${scanId}`);
  }

  async deleteScan(scanId: string) {
    return this.request<void>(`/api/v1/scans/${scanId}`, {
      method: "DELETE",
    });
  }

  // Billing / profile endpoints
  async getProfile() {
    return this.request<UserProfile>("/api/v1/auth/me");
  }

  async getBillingStatus() {
    return this.request<BillingStatus>("/api/v1/billing/status");
  }

  async createCheckout() {
    return this.request<{ checkout_url: string }>("/api/v1/billing/checkout", {
      method: "POST",
    });
  }

  async downloadReport(scanId: string) {
    const headers: Record<string, string> = {};
    if (this.accessToken) {
      headers["Authorization"] = `Bearer ${this.accessToken}`;
    }
    const response = await fetch(
      `${API_BASE}/api/v1/scans/${scanId}/report`,
      { headers }
    );
    if (!response.ok) {
      throw new ApiError(response.status, "Failed to download report");
    }
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `shieldscan-report-${scanId.slice(0, 8)}.pdf`;
    a.click();
    window.URL.revokeObjectURL(url);
  }

  streamScanProgress(scanId: string, onEvent: (data: Record<string, unknown>) => void) {
    const url = `${API_BASE}/api/v1/scans/${scanId}/stream`;
    const eventSource = new EventSource(url);

    eventSource.addEventListener("progress", (e) => {
      onEvent(JSON.parse(e.data));
    });

    eventSource.addEventListener("status", (e) => {
      onEvent(JSON.parse(e.data));
    });

    eventSource.addEventListener("completed", (e) => {
      onEvent({ ...JSON.parse(e.data), event: "completed" });
      eventSource.close();
    });

    eventSource.addEventListener("failed", (e) => {
      onEvent({ ...JSON.parse(e.data), event: "failed" });
      eventSource.close();
    });

    eventSource.onerror = () => {
      eventSource.close();
    };

    return eventSource;
  }
}

export class ApiError extends Error {
  constructor(
    public status: number,
    public detail: string
  ) {
    super(detail);
    this.name = "ApiError";
  }
}

export interface ScanResponse {
  id: string;
  target_url: string;
  status: string;
  score: number | null;
  checks_total: number;
  checks_completed: number;
  error_message: string | null;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  findings_count: number;
}

export interface FindingResponse {
  id: string;
  severity: string;
  category: string;
  title: string;
  description: string;
  location: string | null;
  cwe: string | null;
  owasp: string | null;
  fix: string | null;
  raw_evidence: string | null;
  risk_explanation: string | null;
  framework_fix: string | null;
  detected_framework: string | null;
  created_at: string;
}

export interface ScanDetailResponse extends ScanResponse {
  findings: FindingResponse[];
}

export interface UserProfile {
  id: string;
  email: string;
  full_name: string | null;
  tier: string;
  is_pro: boolean;
  created_at: string;
}

export interface BillingStatus {
  tier: string;
  is_pro: boolean;
  scans_used: number;
  scans_limit: number;
  can_scan: boolean;
}

export const api = new ApiClient();
