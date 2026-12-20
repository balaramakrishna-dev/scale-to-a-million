"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";

import { Avatar } from "@/components/Avatar";
import { createPost } from "@/lib/api";
import { useSession } from "@/lib/session";
import type { Post } from "@/lib/types";

const MAX_BODY_LENGTH = 500;
const WARN_AT = 450;

type PostFormProps = {
  onCreated: (post: Post) => void;
};

export function PostForm({ onCreated }: PostFormProps) {
  const session = useSession();
  const [body, setBody] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!session) {
    return (
      <div className="flex flex-col items-center gap-3 rounded-2xl border border-zinc-200 bg-white px-6 py-8 text-center shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
        <p className="text-lg font-semibold">Join the conversation</p>
        <p className="text-sm text-zinc-500">Log in or create an account to post and like.</p>
        <div className="mt-1 flex gap-2">
          <Link
            href="/login"
            className="rounded-full border border-zinc-300 px-5 py-2 text-sm font-medium transition hover:bg-zinc-100 dark:border-zinc-700 dark:hover:bg-zinc-800"
          >
            Log in
          </Link>
          <Link
            href="/register"
            className="rounded-full bg-indigo-600 px-5 py-2 text-sm font-semibold text-white transition hover:bg-indigo-500"
          >
            Sign up
          </Link>
        </div>
      </div>
    );
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsSubmitting(true);
    setError(null);

    try {
      const post = await createPost({ body: body.trim() });
      onCreated(post);
      setBody("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "could not create post");
    } finally {
      setIsSubmitting(false);
    }
  }

  const canSubmit = body.trim() !== "" && !isSubmitting;
  const remaining = MAX_BODY_LENGTH - body.length;
  const counterColor =
    body.length >= MAX_BODY_LENGTH
      ? "text-red-500"
      : body.length >= WARN_AT
        ? "text-amber-500"
        : "text-zinc-400";

  return (
    <form
      onSubmit={handleSubmit}
      className="rounded-2xl border border-zinc-200 bg-white p-4 shadow-sm dark:border-zinc-800 dark:bg-zinc-900"
    >
      <div className="flex gap-3">
        <Avatar name={session.user.name} />
        <textarea
          value={body}
          onChange={(event) => setBody(event.target.value)}
          placeholder={`What's happening, ${session.user.name.split(" ")[0]}?`}
          aria-label="Post text"
          maxLength={MAX_BODY_LENGTH}
          rows={3}
          className="min-w-0 flex-1 resize-none bg-transparent pt-2 text-lg leading-relaxed placeholder:text-zinc-400 focus:outline-none"
        />
      </div>

      <div className="mt-3 flex items-center justify-between border-t border-zinc-100 pt-3 dark:border-zinc-800">
        <span className={`text-sm tabular-nums ${counterColor}`}>
          {body.length > 0 ? `${remaining} left` : ""}
        </span>
        <button
          type="submit"
          disabled={!canSubmit}
          className="rounded-full bg-indigo-600 px-5 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-500 active:scale-95 disabled:cursor-not-allowed disabled:opacity-40 disabled:active:scale-100"
        >
          {isSubmitting ? "Posting…" : "Post"}
        </button>
      </div>

      {error && (
        <p className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700 dark:bg-red-950/50 dark:text-red-300">
          {error}
        </p>
      )}
    </form>
  );
}
