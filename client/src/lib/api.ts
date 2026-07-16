/**
 * API Client for GitHub Backup Backend
 * Handles all HTTP requests to the FastAPI backend
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

interface RequestOptions {
  method?: "GET" | "POST" | "PUT" | "DELETE" | "PATCH";
  headers?: Record<string, string>;
  body?: unknown;
  token?: string;
}

class APIClient {
  private baseURL: string;
  private token: string | null = null;

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL;
    this.loadToken();
  }

  private loadToken(): void {
    const stored = localStorage.getItem("auth_token");
    if (stored) {
      this.token = stored;
    }
  }

  setToken(token: string): void {
    this.token = token;
    localStorage.setItem("auth_token", token);
  }

  clearToken(): void {
    this.token = null;
    localStorage.removeItem("auth_token");
  }

  private async request<T>(
    endpoint: string,
    options: RequestOptions = {}
  ): Promise<T> {
    const url = `${this.baseURL}${endpoint}`;
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...options.headers,
    };

    if (this.token || options.token) {
      headers["Authorization"] = `Bearer ${options.token || this.token}`;
    }

    const config: RequestInit = {
      method: options.method || "GET",
      headers,
    };

    if (options.body) {
      config.body = JSON.stringify(options.body);
    }

    try {
      const response = await fetch(url, config);

      if (response.status === 401) {
        this.clearToken();
        window.location.href = "/";
      }

      if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(error.detail || `HTTP ${response.status}`);
      }

      if (response.status === 204) {
        return {} as T;
      }

      return await response.json();
    } catch (error) {
      console.error(`API Error [${options.method || "GET"} ${endpoint}]:`, error);
      throw error;
    }
  }

  // Auth Endpoints
  async getGitHubLoginUrl(): Promise<{ url: string }> {
    return this.request("/auth/github/login");
  }

  async getCurrentUser(): Promise<any> {
    return this.request("/auth/me");
  }

  async logout(): Promise<void> {
    await this.request("/auth/logout", { method: "POST" });
    this.clearToken();
  }

  async refreshToken(): Promise<{ access_token: string; token_type: string }> {
    return this.request("/auth/refresh-token", { method: "POST" });
  }

  // Repository Endpoints
  async listRepositories(limit: number = 20, offset: number = 0, syncStatus?: string): Promise<any> {
    let url = `/repositories?limit=${limit}&offset=${offset}`;
    if (syncStatus) {
      url += `&sync_status=${syncStatus}`;
    }
    return this.request(url);
  }

  async getRepository(id: number): Promise<any> {
    return this.request(`/repositories/${id}`);
  }

  async syncRepositoriesFromGitHub(): Promise<any> {
    return this.request("/repositories/sync-from-github", { method: "POST" });
  }

  async triggerRepositorySync(repoId: number): Promise<any> {
    return this.request(`/repositories/${repoId}/trigger-sync`, { method: "POST" });
  }

  // Issues Endpoints
  async listIssues(
    repoId?: number,
    state?: "open" | "closed",
    limit: number = 20,
    offset: number = 0
  ): Promise<any> {
    let url = `/issues?limit=${limit}&offset=${offset}`;
    if (repoId) url += `&repo_id=${repoId}`;
    if (state) url += `&state=${state}`;
    return this.request(url);
  }

  async getIssue(id: number): Promise<any> {
    return this.request(`/issues/${id}`);
  }

  async listRepositoryIssues(
    repoId: number,
    state?: "open" | "closed",
    limit: number = 20,
    offset: number = 0
  ): Promise<any> {
    let url = `/issues/repository/${repoId}?limit=${limit}&offset=${offset}`;
    if (state) url += `&state=${state}`;
    return this.request(url);
  }

  // Pull Requests Endpoints
  async listPullRequests(
    repoId?: number,
    state?: "open" | "closed" | "merged",
    limit: number = 20,
    offset: number = 0
  ): Promise<any> {
    let url = `/pull-requests?limit=${limit}&offset=${offset}`;
    if (repoId) url += `&repo_id=${repoId}`;
    if (state) url += `&state=${state}`;
    return this.request(url);
  }

  async getPullRequest(id: number): Promise<any> {
    return this.request(`/pull-requests/${id}`);
  }

  async listRepositoryPullRequests(
    repoId: number,
    state?: "open" | "closed" | "merged",
    limit: number = 20,
    offset: number = 0
  ): Promise<any> {
    let url = `/pull-requests/repository/${repoId}?limit=${limit}&offset=${offset}`;
    if (state) url += `&state=${state}`;
    return this.request(url);
  }

  // Sync Endpoints
  async getSyncStatus(): Promise<any> {
    return this.request("/sync/status");
  }

  async listSyncLogs(
    repoId?: number,
    status?: string,
    limit: number = 20,
    offset: number = 0
  ): Promise<any> {
    let url = `/sync/logs?limit=${limit}&offset=${offset}`;
    if (repoId) url += `&repo_id=${repoId}`;
    if (status) url += `&status=${status}`;
    return this.request(url);
  }

  async getSyncLog(id: number): Promise<any> {
    return this.request(`/sync/logs/${id}`);
  }

  async triggerSync(
    repoId: number,
    syncType: "clone" | "metadata" | "full" = "full"
  ): Promise<any> {
    return this.request(`/sync/repository/${repoId}/trigger?sync_type=${syncType}`, {
      method: "POST",
    });
  }

  async getLastSync(repoId: number): Promise<any> {
    return this.request(`/sync/repository/${repoId}/last-sync`);
  }
}

export const apiClient = new APIClient();
