"use client";

import Link from "next/link";

import { Avatar } from "@/components/Avatar";
import { logout } from "@/lib/api";
import { useSession } from "@/lib/session";

export function UserMenu() {
  const session = useSession();

  if (!session) {
    return (
      <div className="flex items-center gap-2">
        <Link
          href="/login"
          className="rounded-full px-3.5 py-1.5 text-sm font-medium transition hover:bg-zinc-100 dark:hover:bg-zinc-800"
        >
          Log in
        </Link>
        <Link
          href="/register"
          className="rounded-full bg-indigo-600 px-3.5 py-1.5 text-sm font-semibold text-white transition hover:bg-indigo-500"
        >
          Sign up
        </Link>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-3">
      <div className="flex items-center gap-2">
        <Avatar name={session.user.name} size="sm" />
        <span className="hidden max-w-[10rem] truncate text-sm font-medium sm:block">
          {session.user.name}
        </span>
      </div>
      <button
        type="button"
        onClick={() => void logout()}
        className="rounded-full border border-zinc-300 px-3 py-1 text-sm transition hover:bg-zinc-100 dark:border-zinc-700 dark:hover:bg-zinc-800"
      >
        Log out
      </button>
    </div>
  );
}
