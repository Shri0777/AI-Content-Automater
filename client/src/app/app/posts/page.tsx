"use client";

import { useEffect, useState } from "react";

import { PostRow } from "@/components/PostRow";
import { Button, ButtonLink, Empty, ErrorNote, PageHeader, SkeletonList } from "@/components/ui";
import { api } from "@/lib/api";
import { useSession } from "@/lib/session";
import type { Page, Post } from "@/lib/types";

const FILTERS = [
  { status: "", label: "All" },
  { status: "awaiting_approval", label: "Waiting for you" },
  { status: "approved", label: "Approved" },
  { status: "published", label: "Published" },
  { status: "failed", label: "Failed" },
  { status: "skipped", label: "Skipped" },
];

export default function PostsPage() {
  const { user } = useSession();
  const [filter, setFilter] = useState("");
  const [page, setPage] = useState<Page<Post> | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [loadingMore, setLoadingMore] = useState(false);

  useEffect(() => {
    api.posts(filter).then(setPage).catch(setError);
  }, [filter]);

  function choose(status: string) {
    setPage(null);
    setFilter(status);
  }

  async function loadMore() {
    if (!page?.next) return;
    setLoadingMore(true);
    const more = await api.postPage(page.next).catch((caught) => {
      setError(caught);
      return null;
    });
    if (more) setPage({ ...more, results: [...page.results, ...more.results] });
    setLoadingMore(false);
  }

  return (
    <>
      <PageHeader title="Posts" intro="Every post your plans have made, newest first." />
      <div role="group" aria-label="Show posts" className="mt-6 flex flex-wrap gap-2">
        {FILTERS.map((item) => {
          const on = filter === item.status;
          return (
            <button
              key={item.status}
              type="button"
              aria-pressed={on}
              onClick={() => choose(item.status)}
              className={`relative min-h-11 overflow-hidden border px-4 transition-[border-color,color] duration-300 ${
                on ? "border-ink text-paper" : "border-ink/20 text-ink hover:border-ink"
              }`}
            >
              <span
                aria-hidden="true"
                className={`absolute inset-0 origin-left bg-ink transition-transform duration-300 ease-out-expo ${on ? "scale-x-100" : "scale-x-0"}`}
              />
              <span className="relative">{item.label}</span>
            </button>
          );
        })}
      </div>
      <div className="mt-8">
        <ErrorNote error={error} />
        {!page && !error && <SkeletonList rows={5} label="Loading posts" />}
        {page && page.results.length === 0 && (
          <Empty
            title="No posts here yet"
            icon="posts"
            action={<ButtonLink href="/app/plans" variant="secondary" trailing="arrowRight">Open your plans</ButtonLink>}
          >
            <p>Open a plan and choose “Make a post now”, or wait for its next scheduled time.</p>
          </Empty>
        )}
        {page && page.results.length > 0 && (
          <ul key={filter} className="stagger border-t border-ink/15">
            {page.results.map((post) => (
              <PostRow key={post.id} post={post} detailed timeZone={user?.timezone} />
            ))}
          </ul>
        )}
        {page?.next && (
          <Button variant="secondary" className="mt-6" busy={loadingMore} onClick={loadMore} icon="chevronDown">
            Show more
          </Button>
        )}
      </div>
    </>
  );
}
