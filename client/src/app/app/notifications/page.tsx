"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

import { useToast } from "@/components/Feedback";
import { Icon, type IconName } from "@/components/Icon";
import { Button, Empty, ErrorNote, PageHeader, SkeletonList } from "@/components/ui";
import { api } from "@/lib/api";
import { timeAgo } from "@/lib/format";
import type { Notification } from "@/lib/types";

const RELATED_PATHS: Record<string, string> = {
  post: "/app/posts/",
  contentplan: "/app/plans/",
};

const RELATED_PAGES: Record<string, string> = {
  socialaccount: "/app/accounts",
  providercredential: "/app/keys",
};

const RELATED_ICONS: Record<string, IconName> = {
  post: "posts",
  contentplan: "plans",
  socialaccount: "accounts",
  providercredential: "key",
};

function NotificationRow({ notification, onRead }: { notification: Notification; onRead: () => void }) {
  const unread = notification.read_at === null;
  const base = RELATED_PATHS[notification.related_type];
  const href = base && notification.related_id ? `${base}${notification.related_id}` : RELATED_PAGES[notification.related_type] ?? null;
  return (
    <li
      className={`flex flex-col gap-3 border-b border-ink/8 py-4 transition-opacity duration-500 sm:flex-row sm:items-start sm:justify-between ${unread ? "" : "opacity-65"}`}
    >
      <div className="flex gap-4">
        <span
          aria-hidden="true"
          className={`relative flex size-10 shrink-0 items-center justify-center transition-colors duration-500 ${unread ? "bg-signal/10 text-signal" : "bg-mist text-body"}`}
        >
          <Icon name={RELATED_ICONS[notification.related_type] ?? "bell"} className="size-[1.15rem]" />
          {unread && <span className="pop absolute -top-1 -right-1 size-2.5 bg-signal ring-2 ring-paper" />}
        </span>
        <div>
          <p className="text-ink">
            {notification.title}
            {unread && <span className="sr-only"> (unread)</span>}
          </p>
          <p>{notification.message}</p>
          <p className="mt-1 text-sm text-body">{timeAgo(notification.created_at)}</p>
        </div>
      </div>
      <div className="flex shrink-0 gap-4 pl-14 sm:pl-0">
        {href && (
          <Link href={href} onClick={unread ? onRead : undefined} className="group inline-flex min-h-11 items-center gap-1.5 py-2 text-signal">
            Open
            <Icon name="arrowRight" className="lean size-4" />
          </Link>
        )}
        {unread && (
          <button type="button" onClick={onRead} className="inline-flex min-h-11 items-center gap-1.5 py-2 underline-offset-4 hover:underline">
            <Icon name="check" className="size-4" />
            Mark read
          </button>
        )}
      </div>
    </li>
  );
}

export default function NotificationsPage() {
  const toast = useToast();
  const [items, setItems] = useState<Notification[] | null>(null);
  const [error, setError] = useState<unknown>(null);
  const load = useCallback(() => api.notifications().then((page) => setItems(page.results)).catch(setError), []);
  useEffect(() => { load(); }, [load]);

  async function markRead(id: string) {
    await api.markRead(id).catch(setError);
    load();
  }

  const unreadCount = items?.filter((item) => item.read_at === null).length ?? 0;

  return (
    <>
      <PageHeader
        title="Notifications"
        intro="What happened while you were away."
        action={
          unreadCount > 0 ? (
            <Button
              variant="secondary"
              icon="check"
              onClick={() =>
                api
                  .markAllRead()
                  .then(() => {
                    toast("All marked read");
                    return load();
                  })
                  .catch(setError)
              }
            >
              Mark all read
            </Button>
          ) : undefined
        }
      />
      <div className="mt-6">
        <ErrorNote error={error} />
        {!items && !error && <SkeletonList rows={4} label="Loading notifications" />}
        {items?.length === 0 && (
          <Empty title="You are all caught up" icon="bell">
            <p>When a post needs you, is published or fails, it shows up here.</p>
          </Empty>
        )}
        {items && items.length > 0 && (
          <ul className="stagger">{items.map((item) => <NotificationRow key={item.id} notification={item} onRead={() => markRead(item.id)} />)}</ul>
        )}
      </div>
    </>
  );
}
