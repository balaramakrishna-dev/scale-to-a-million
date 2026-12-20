"use client";

import { useEffect, useState } from "react";

import { PostCard } from "@/components/PostCard";
import { PostForm } from "@/components/PostForm";
import { listPosts } from "@/lib/api";
import type { Post } from "@/lib/types";

const PAGE_SIZE = 20;

function errorMessage(err: unknown): string {
  return err instanceof Error ? err.message : "could not load posts";
}

/** Grey placeholder shaped like a post, shown while the first page loads. */
function PostSkeleton() {
  return (
    <div className="flex animate-pulse gap-3 rounded-2xl border border-zinc-200 bg-white p-4 dark:border-zinc-800 dark:bg-zinc-900">
      <div className="h-11 w-11 shrink-0 rounded-full bg-zinc-200 dark:bg-zinc-800" />
      <div className="flex flex-1 flex-col gap-2 pt-1">
        <div className="h-3 w-1/3 rounded bg-zinc-200 dark:bg-zinc-800" />
        <div className="h-3 w-full rounded bg-zinc-200 dark:bg-zinc-800" />
        <div className="h-3 w-2/3 rounded bg-zinc-200 dark:bg-zinc-800" />
      </div>
    </div>
  );
}

export function Feed() {
  const [posts, setPosts] = useState<Post[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [hasMore, setHasMore] = useState(true);
  const [error, setError] = useState<string | null>(null);
  // Bumping this number re-runs the effect below, which reloads the first page.
  const [reloadKey, setReloadKey] = useState(0);

  // Load the first page when the component appears, and again on "Try again".
  useEffect(() => {
    // If the component unmounts before the request finishes (or React runs
    // this effect twice in development), ignore the stale response.
    let ignore = false;

    listPosts(PAGE_SIZE, 0)
      .then((page) => {
        if (ignore) return;
        setPosts(page.items);
        setHasMore(page.items.length === PAGE_SIZE);
      })
      .catch((err: unknown) => {
        if (!ignore) setError(errorMessage(err));
      })
      .finally(() => {
        if (!ignore) setIsLoading(false);
      });

    return () => {
      ignore = true;
    };
  }, [reloadKey]);

  function handleRetry() {
    setIsLoading(true);
    setError(null);
    setReloadKey((key) => key + 1);
  }

  async function handleLoadMore() {
    setIsLoading(true);
    setError(null);
    try {
      const page = await listPosts(PAGE_SIZE, posts.length);
      setPosts((current) => [...current, ...page.items]);
      setHasMore(page.items.length === PAGE_SIZE);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  function handleCreated(post: Post) {
    setPosts((current) => [post, ...current]);
  }

  function handleUpdated(updated: Post) {
    setPosts((current) => current.map((post) => (post.id === updated.id ? updated : post)));
  }

  const isFirstLoad = isLoading && posts.length === 0;

  return (
    <div className="flex flex-col gap-4">
      <PostForm onCreated={handleCreated} />

      {error && (
        <div className="flex items-center justify-between gap-3 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/50 dark:text-red-300">
          <span>Couldn&apos;t load posts: {error}</span>
          <button
            type="button"
            onClick={posts.length === 0 ? handleRetry : handleLoadMore}
            className="shrink-0 rounded-full bg-red-600 px-3 py-1 font-medium text-white hover:bg-red-500"
          >
            Try again
          </button>
        </div>
      )}

      {isFirstLoad && (
        <>
          <PostSkeleton />
          <PostSkeleton />
          <PostSkeleton />
        </>
      )}

      {posts.map((post) => (
        <PostCard key={post.id} post={post} onUpdated={handleUpdated} />
      ))}

      {!isLoading && posts.length === 0 && !error && (
        <div className="rounded-2xl border border-dashed border-zinc-300 px-6 py-12 text-center dark:border-zinc-700">
          <p className="text-lg font-semibold">No posts yet</p>
          <p className="mt-1 text-sm text-zinc-500">Be the first to say something.</p>
        </div>
      )}

      {hasMore && posts.length > 0 && (
        <button
          type="button"
          onClick={handleLoadMore}
          disabled={isLoading}
          className="mx-auto rounded-full border border-zinc-300 bg-white px-6 py-2 text-sm font-medium shadow-sm transition hover:bg-zinc-50 disabled:opacity-50 dark:border-zinc-700 dark:bg-zinc-900 dark:hover:bg-zinc-800"
        >
          {isLoading ? "Loading…" : "Load more"}
        </button>
      )}

      {!hasMore && posts.length > 0 && (
        <p className="py-4 text-center text-sm text-zinc-400">You&apos;re all caught up</p>
      )}
    </div>
  );
}
