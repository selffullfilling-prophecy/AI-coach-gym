export type AuthUser = {
  username: string;
  role: "user" | "admin" | string;
  email?: string;
  display_name?: string;
  avatar_url?: string;
  auth_provider?: "password" | "google" | string;
};

export type AuthSession = {
  user: AuthUser;
  access_token: string;
  token_type: "bearer" | string;
};

export type AuthPayload = {
  username: string;
  password: string;
  email?: string;
};
