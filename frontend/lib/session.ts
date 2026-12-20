// Keeps the logged-in session (tokens + user) in localStorage, and lets
// React components subscribe to it with useSyncExternalStore.
//
// Note: localStorage is readable by any script on the page, so an XSS bug
// could steal tokens. httpOnly cookies are safer; we use localStorage here
// because it keeps the backend simple while we focus on scaling.

import { useSyncExternalStore } from "react";

import type { User } from "@/lib/types";

export type Session = {
  accessToken: string;
  refreshToken: string;
  user: User;
};

const STORAGE_KEY = "scale.session";

// undefined = not read from localStorage yet; null = logged out.
let current: Session | null | undefined;
const listeners = new Set<() => void>();

function readStorage(): Session | null {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    return raw ? (JSON.parse(raw) as Session) : null;
  } catch {
    return null;
  }
}

export function getSession(): Session | null {
  if (typeof window === "undefined") return null;
  if (current === undefined) current = readStorage();
  return current;
}

export function setSession(session: Session | null): void {
  current = session;
  if (session) {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(session));
  } else {
    window.localStorage.removeItem(STORAGE_KEY);
  }
  listeners.forEach((listener) => listener());
}

function subscribe(listener: () => void): () => void {
  listeners.add(listener);

  // Log in or out in one tab, and every other open tab follows.
  function onStorage(event: StorageEvent) {
    if (event.key !== STORAGE_KEY) return;
    current = readStorage();
    listener();
  }
  window.addEventListener("storage", onStorage);

  return () => {
    listeners.delete(listener);
    window.removeEventListener("storage", onStorage);
  };
}

/** The current session, or null when logged out. Re-renders on login/logout. */
export function useSession(): Session | null {
  // On the server there is no localStorage, so render as logged out.
  return useSyncExternalStore(subscribe, getSession, () => null);
}
