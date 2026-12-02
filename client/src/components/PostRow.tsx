"use client";

/*
 * One post in a list: an icon for where it is, what it is about, when, and
 * its status. The whole row is the link; its arrow leans in on hover.
 */

import Link from "next/link";

import { Icon, type IconName } from "@/components/Icon";
import { StatusBadge } from "@/components/ui";
import { formatWhen, isInProgress, timeAgo } from "@/lib/format";
import type { Post, PostStatus } from "@/lib/types";

const STATUS_ICON: Record<PostStatus, IconName> = {
  researching: "news",
  drafting: "pen",
  imaging: "image",
  reviewing: "review",
  correcting: "review",
  awaiting_approval: "person",
  approved: "check",
  publishing: "send",
  published: "send",
  rejected: "close",
  expired: "clock",
  skipped: "skip",
  failed: "alert",
};

function iconTone(status: PostStatus): string {
  if (status === "awaiting_approval") return "bg-signal text-paper";
  if (status === "published") return "bg-ok/10 text-ok";
  if (status === "failed") return "bg-danger/10 text-danger";
  if (isInProgress(status)) return "bg-signal/10 text-signal";
  if (status === "approved") return "bg-ink/10 text-ink";
  return "bg-mist text-body";
}

export function PostRow({ post, detailed = false, timeZone }: { post: Post; detailed?: boolean; timeZone?: string }) {
  const when = detailed && post.scheduled_for ? `Posts ${formatWhen(post.scheduled_for, timeZone)}` : timeAgo(detailed ? post.created_at : post.updated_at);
  return (
    <li className="@container">
      <Link
        href={`/app/posts/${post.id}`}
        className="group -mx-3 grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-4 gap-y-2 border-b border-ink/8 px-3 py-4 transition-colors duration-200 hover:bg-wash @xl:grid-cols-[auto_minmax(0,1fr)_auto]"
      >
        <span aria-hidden="true" className={`row-span-2 flex size-10 items-center justify-center self-start @xl:row-span-1 @xl:self-center ${iconTone(post.status)}`}>
          <Icon name={STATUS_ICON[post.status]} className="size-[1.15rem]" />
        </span>
        <span className="min-w-0">
          <span className="text-ink">{post.topic_name ?? "Post"}</span>
          {post.format !== "news" && <span className="text-signal"> · {post.format}</span>}
          <span className="text-body"> for {post.plan_name}</span>
          {detailed && post.status_reason && <span className="mt-1 block text-sm text-body">{post.status_reason}</span>}
        </span>
        <span className="flex flex-wrap items-center gap-3 text-sm">
          <span className="text-body tabular-nums">{when}</span>
          <StatusBadge status={post.status} />
          <Icon name="arrowRight" className="lean hidden size-4 text-ink/40 transition-colors group-hover:text-ink @xl:block" />
        </span>
      </Link>
    </li>
  );
}
