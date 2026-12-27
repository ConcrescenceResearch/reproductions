/** Hand-written core of the Concrescence client. No dependencies; needs a global `fetch` (Node 18+, browsers, Workers). */

export type Scalar = string | number | boolean;
export type Filters = Record<string, Scalar>;
export interface RowsQuery { filters?: Filters; sort?: string; limit?: number; offset?: number; columns?: string }
export interface Rows<Row> {
  dataset: string; title: string; version: string; license: string; citation: string; limits: string;
  files: { csv: string | null; json: string | null }; total: number; offset: number; limit: number; columns: string[]; rows: Row[];
}
export interface ColumnSummary {
  name: string; type: string; present: number; missing: number; distinct?: number;
  min?: number | string; max?: number | string; mean?: number; median?: number; sum?: number; top?: { value: string; rows: number }[];
}
export interface Summary { dataset: string; title: string; license: string; citation: string; limits: string; rows: number; columns: ColumnSummary[] }
export interface Schema {
  dataset: string; title: string; question: string; method: string; limits: string; license: string; citation: string; sources: string[]; rows: number;
  fields: { name: string; type: string; description: string }[];
}
export interface Link { rel: string; id: string; method: string; confirmed?: boolean }
export interface AtlasRecord {
  id: string; type: string; title: string; summary: string; data: Record<string, unknown>; source: string; sourceUrl: string; retrieved: string;
  origin: "third_party" | "concrescence"; links: Link[]; license: string | null; licenseUrl: string | null; citation: string; notice: string;
}
export interface SearchHit { id: string; type: string; title: string; subtitle: string; date: string }
export interface SearchResult {
  query: string; results: SearchHit[]; partial: boolean; more: boolean; skippedTypes: string[]; ignoredWords: string[];
  types?: { type: string; matches: number }[];
}
export interface Linked {
  id: string; title: string; sourceUrl: string; retrieved: string;
  outgoing: (Link & { title: string | null; summary: string | null; found: boolean })[];
  incoming: { available: boolean; total: number | null; links: Link[] };
}
export interface LiveResult {
  source: string; sourceName: string; license: string; retrieved: string; origin: "third_party"; query: string;
  results: { id: string; title: string; url: string | null; date: string | null }[];
}
export interface Triage {
  order: string; sources: string[];
  results: {
    cve: string; found: boolean; severity?: string | null; cvss?: number | null; cwe?: string[]; vendors?: string[]; knownExploited?: boolean;
    kev?: { dateAdded: string; dueDate: string; ransomware: string } | null; epss?: { score: number; percentile: number } | null; sourceUrl?: string; retrieved?: string;
  }[];
}
export interface Citation { id: string; citation: string; bibtex: string; csl: Record<string, unknown>; license: string | null; attribution: string | null }
export interface ClientOptions { baseUrl?: string; apiKey?: string; timeoutMs?: number; fetch?: typeof fetch }

export class APIError extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string, message: string) {
    super(`${status} ${code}: ${message}`);
    this.status = status;
    this.code = code;
  }
}

export class Core {
  readonly baseUrl: string;
  private apiKey: string | undefined;
  private timeoutMs: number;
  private fetcher: typeof fetch;

  constructor(options: ClientOptions = {}) {
    const url = new URL(options.baseUrl ?? "https://concrescence.si");
    const local = ["127.0.0.1", "localhost", "[::1]"].includes(url.hostname);
    if (url.protocol !== "https:" && !(url.protocol === "http:" && local)) throw new TypeError("baseUrl must use https");
    this.baseUrl = url.href.replace(/\/+$/, "");
    this.apiKey = options.apiKey;
    this.timeoutMs = options.timeoutMs ?? 20_000;
    this.fetcher = options.fetch ?? ((input, init) => fetch(input, init));
  }

  protected async request<T>(path: string, params: Record<string, Scalar | undefined | null> = {}, body?: unknown): Promise<T> {
    const query = new URLSearchParams();
    for (const [key, value] of Object.entries(params)) if (value !== undefined && value !== null) query.append(key, String(value));
    const headers: Record<string, string> = { Accept: "application/json" };
    if (this.apiKey) headers.Authorization = `Bearer ${this.apiKey}`;
    if (body !== undefined) headers["Content-Type"] = "application/json";
    // Redirects are refused so the key is never carried to another host.
    const response = await this.fetcher(`${this.baseUrl}${path}${query.size ? `?${query}` : ""}`, {
      method: body === undefined ? "GET" : "POST", headers, redirect: "error", signal: AbortSignal.timeout(this.timeoutMs),
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    const data = (await response.json().catch(() => null)) as any;
    if (!response.ok) throw new APIError(response.status, data?.error?.code ?? "http", data?.error?.message ?? response.statusText);
    return data as T;
  }

  protected rows<Row>(dataset: string, { filters, ...rest }: RowsQuery = {}): Promise<Rows<Row>> {
    return this.request(`/api/v1/datasets/${dataset}/rows`, { ...filters, ...rest });
  }

  search(q: string, options: { type?: string; limit?: number } = {}): Promise<SearchResult> {
    return this.request("/api/v1/search", { q, ...options });
  }
  record(id: string): Promise<AtlasRecord> {
    return this.request(`/api/v1/records/${encodeURIComponent(id)}`);
  }
  catalog(): Promise<Record<string, unknown>> {
    return this.request("/api/v1/catalog");
  }
  /** Resolved real-world entities: give q, id, from and to, or state (with technology). Joins marked name_candidate are not confirmed identity. */
  entities(query: { id?: string; q?: string; type?: string; has?: string; sort?: "slipped"; from?: string; to?: string; state?: string; technology?: string; limit?: number } = {}): Promise<Record<string, unknown>> {
    return this.request("/api/v1/entities", query);
  }
  listings(): Promise<{ listings: Record<string, unknown>[] }> {
    return this.request("/api/v1/listings");
  }
  /** Returns a hosted checkout link. A person opens it and pays. */
  checkout(listingId: string): Promise<{ url: string }> {
    return this.request("/api/v1/checkout", {}, { listing: listingId });
  }
  /** The static download URL of a whole dataset: no API request per row, no key sent. */
  async datasetFile(dataset: string, format: "csv" | "json" = "csv"): Promise<string> {
    const found = await this.request<{ files: { format: string; url: string }[] }>(`/api/v1/datasets/${encodeURIComponent(dataset)}`);
    const file = found.files.find((f) => f.format === format);
    if (!file) throw new APIError(404, "not_found", `No ${format} file.`);
    return file.url;
  }
}
