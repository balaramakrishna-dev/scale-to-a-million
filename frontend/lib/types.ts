// These types mirror the Pydantic schemas in backend/app/schemas/.

export type Post = {
  id: number;
  author_id: number;
  author: string;
  body: string;
  like_count: number;
  created_at: string;
};

export type PostList = {
  items: Post[];
  limit: number;
  offset: number;
};

export type PostCreate = {
  body: string;
};

export type User = {
  id: number;
  email: string;
  name: string;
  created_at: string;
};

export type TokenResponse = {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user: User;
};

export type RegisterRequest = {
  email: string;
  name: string;
  password: string;
};

export type LoginRequest = {
  email: string;
  password: string;
};
