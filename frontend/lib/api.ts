import { getSession, setSession } from "@/lib/session";
import type {
  LoginRequest,
  Post,
  PostCreate,
  PostList,
  RegisterRequest,
  TokenResponse,
} from "@/lib/types";

/** An error response from the API, with its HTTP status code. */
export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function toApiError(response: Response): Promise<ApiError> {
  const body = await response.json().catch(() => null);
  // FastAPI sends {"detail": "..."} for errors, or a list of field errors for 422.
  const detail = body?.detail;
  const message =
    typeof detail === "string"
      ? detail
      : Array.isArray(detail) && typeof detail[0]?.msg === "string"
        ? detail[0].msg
        : response.statusText;
  return new ApiError(response.status, message || "request failed");
}

function send(path: string, init: RequestInit | undefined, accessToken?: string) {
  return fetch(`/api${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
      ...init?.headers,
    },
  });
}

function saveTokens(tokens: TokenResponse): void {
  setSession({
    accessToken: tokens.access_token,
    refreshToken: tokens.refresh_token,
    user: tokens.user,
  });
}

// If several requests get a 401 at once, they all wait for one shared refresh.
// Otherwise they would race, and every refresh after the first would fail,
// because each refresh token works only once.
let refreshing: Promise<boolean> | null = null;

function refreshTokens(): Promise<boolean> {
  refreshing ??= (async () => {
    const session = getSession();
    if (!session) return false;
    const response = await send("/auth/refresh", {
      method: "POST",
      body: JSON.stringify({ refresh_token: session.refreshToken }),
    });
    if (!response.ok) {
      setSession(null); // refresh token expired or revoked: log out
      return false;
    }
    saveTokens((await response.json()) as TokenResponse);
    return true;
  })().finally(() => {
    refreshing = null;
  });
  return refreshing;
}

/** Send a request with the access token. If it has expired, refresh once and retry. */
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response = await send(path, init, getSession()?.accessToken);

  // A 401 from /auth/* means wrong credentials, not an expired token.
  const canRefresh = !path.startsWith("/auth/") && getSession() !== null;
  if (response.status === 401 && canRefresh && (await refreshTokens())) {
    response = await send(path, init, getSession()?.accessToken);
  }

  if (!response.ok) throw await toApiError(response);
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

// ---- auth ----

export async function register(payload: RegisterRequest): Promise<void> {
  saveTokens(await request<TokenResponse>("/auth/register", { method: "POST", body: JSON.stringify(payload) }));
}

export async function login(payload: LoginRequest): Promise<void> {
  saveTokens(await request<TokenResponse>("/auth/login", { method: "POST", body: JSON.stringify(payload) }));
}

export async function logout(): Promise<void> {
  const session = getSession();
  setSession(null);
  if (session) {
    // Tell the server to revoke the refresh token. Logging out locally
    // already happened, so a failure here is not shown to the user.
    await send("/auth/logout", {
      method: "POST",
      body: JSON.stringify({ refresh_token: session.refreshToken }),
    }).catch(() => undefined);
  }
}

// ---- posts ----

export function listPosts(limit: number, offset: number): Promise<PostList> {
  const params = new URLSearchParams({ limit: String(limit), offset: String(offset) });
  return request<PostList>(`/posts?${params}`);
}

export function createPost(payload: PostCreate): Promise<Post> {
  return request<Post>("/posts", { method: "POST", body: JSON.stringify(payload) });
}

export function likePost(postId: number): Promise<Post> {
  return request<Post>(`/posts/${postId}/like`, { method: "POST" });
}

export function unlikePost(postId: number): Promise<Post> {
  return request<Post>(`/posts/${postId}/like`, { method: "DELETE" });
}
