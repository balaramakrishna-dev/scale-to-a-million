"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { Avatar } from "@/components/Avatar";
import { likePost, unlikePost } from "@/lib/api";
import { compactNumber, timeAgo } from "@/lib/format";
import { useSession } from "@/lib/session";
import type { Post } from "@/lib/types";

type PostCardProps = {
  post: Post;
  onUpdated: (post: Post) => void;
};

function HeartIcon({ filled }: { filled: boolean }) {
  return (
    <svg
      viewBox="0 0 24 24"
      aria-hidden="true"
      className="h-5 w-5"
      fill={filled ? "currentColor" : "none"}
      stroke="currentColor"
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z" />
    </svg>
  );
}

export function PostCard({ post, onUpdated }: PostCardProps) {
  const router = useRouter();
  const session = useSession();
  const [isLiking, setIsLiking] = useState(false);
  // Did you like this post during this visit? The feed API does not say which
  // posts you liked before (that would cost an extra join per feed request),
  // so this starts as false. Liking again is harmless: the server counts it once.
  const [likedByMe, setLikedByMe] = useState(false);
  // Changing the key restarts the pop animation on every click.
  const [popKey, setPopKey] = useState(0);

  async function handleLike() {
    if (!session) {
      router.push("/login");
      return;
    }

    setIsLiking(true);
    if (!likedByMe) setPopKey((key) => key + 1);
    try {
      // Use the like_count the server returns, not a local +1:
      // other users may have liked the post in the meantime.
      const updated = likedByMe ? await unlikePost(post.id) : await likePost(post.id);
      setLikedByMe(!likedByMe);
      onUpdated(updated);
    } catch (err) {
      console.error("like failed", err);
    } finally {
      setIsLiking(false);
    }
  }

  return (
    <article className="flex gap-3 rounded-2xl border border-zinc-200 bg-white p-4 shadow-sm transition hover:shadow-md dark:border-zinc-800 dark:bg-zinc-900">
      <Avatar name={post.author} />

      <div className="min-w-0 flex-1">
        <header className="flex items-baseline gap-2">
          <span className="truncate font-semibold">{post.author}</span>
          <span className="text-zinc-400">·</span>
          <time
            dateTime={post.created_at}
            title={new Date(post.created_at).toLocaleString()}
            className="shrink-0 text-sm text-zinc-500"
          >
            {timeAgo(post.created_at)}
          </time>
        </header>

        <p className="mt-1 whitespace-pre-wrap break-words leading-relaxed text-zinc-800 dark:text-zinc-200">
          {post.body}
        </p>

        <div className="mt-3 flex items-center">
          <button
            type="button"
            onClick={handleLike}
            disabled={isLiking}
            aria-label={`${likedByMe ? "Unlike" : "Like"} post, ${post.like_count} likes`}
            aria-pressed={likedByMe}
            className={`group -ml-2 flex items-center gap-1.5 rounded-full px-2 py-1 text-sm transition hover:bg-rose-50 hover:text-rose-600 disabled:cursor-wait dark:hover:bg-rose-950/40 ${
              likedByMe ? "text-rose-600" : "text-zinc-500"
            }`}
          >
            <span key={popKey} className={popKey > 0 ? "animate-pop" : undefined}>
              <HeartIcon filled={likedByMe} />
            </span>
            <span className="tabular-nums">{compactNumber(post.like_count)}</span>
          </button>
        </div>
      </div>
    </article>
  );
}
