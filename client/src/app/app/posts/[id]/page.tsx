"use client";

import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import { useToast } from "@/components/Feedback";
import { GUIDE_KIND_LABELS, GuideContent } from "@/components/GuideContent";
import { Icon } from "@/components/Icon";
import { PipelineTrack } from "@/components/PipelineTrack";
import { PosterImage } from "@/components/PosterImage";
import { PressPlaceholder } from "@/components/PressPreview";
import { SlideGallery } from "@/components/SlideGallery";
import { Publications, ReviewPanel, Steps, Versions } from "@/components/PostParts";
import { areaClass, BackLink, Button, ErrorNote, SectionHeading, StatusBadge } from "@/components/ui";
import { api } from "@/lib/api";
import { formatWhen, isInProgress } from "@/lib/format";
import { useSession } from "@/lib/session";
import type { PostDetail, PostVersion } from "@/lib/types";

/** The version that is shown and will be published, as the API says. */
function shownVersion(post: PostDetail): PostVersion | undefined {
  return post.versions.find((version) => version.number === post.final_version);
}

/** True while the post may change soon: being made, or approved and due. */
function changesSoon(post: PostDetail): boolean {
  if (isInProgress(post.status)) return true;
  const due = !post.scheduled_for || new Date(post.scheduled_for).getTime() <= Date.now();
  return post.status === "approved" && due;
}

function EditForm({ post, version, onSaved, onCancel }: { post: PostDetail; version: PostVersion; onSaved: (post: PostDetail) => void; onCancel: () => void }) {
  const [error, setError] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const [caption, setCaption] = useState(version.caption);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true);
    try {
      const points = String(form.get("points"))
        .split("\n")
        .map((point) => point.trim())
        .filter(Boolean);
      onSaved(await api.editPost(post.id, String(form.get("headline")), String(form.get("caption")), points));
    } catch (caught) {
      setError(caught);
      setBusy(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="drop-in flex flex-col gap-5 border border-ink/12 bg-wash p-5 sm:p-6">
      <p className="flex items-center gap-2 text-ink">
        <Icon name="pen" className="size-[1.1rem] text-signal" />
        Your version. The AI will not change or re-check it.
      </p>
      <label className="flex flex-col gap-1.5">
        <span className="text-sm">Headline (on the poster)</span>
        <input name="headline" defaultValue={version.headline} maxLength={90} className={`${areaClass} py-2.5 text-xl`} />
      </label>
      <label className="flex flex-col gap-1.5">
        <span className="text-sm">Key points, one slide each (one per line, up to 5)</span>
        <textarea name="points" defaultValue={version.points.join("\n")} rows={5} className={areaClass} />
      </label>
      <label className="flex flex-col gap-1.5">
        <span className="flex justify-between gap-4 text-sm">
          Caption
          <span className="text-body tabular-nums">{caption.length} / 3000</span>
        </span>
        <textarea
          name="caption"
          value={caption}
          onChange={(event) => setCaption(event.target.value)}
          rows={8}
          maxLength={3000}
          required
          className={areaClass}
        />
      </label>
      <ErrorNote error={error} />
      <div className="flex flex-wrap gap-2">
        <Button type="submit" busy={busy} icon="check">Save my version</Button>
        <Button type="button" variant="quiet" onClick={onCancel}>Cancel</Button>
      </div>
    </form>
  );
}

function Decision({ post, onChange }: { post: PostDetail; onChange: (post: PostDetail) => void }) {
  const toast = useToast();
  const [busy, setBusy] = useState<"" | "approve" | "reject">("");
  const [error, setError] = useState<unknown>(null);
  async function decide(choice: "approve" | "reject") {
    setBusy(choice);
    setError(null);
    try {
      const updated = choice === "approve" ? await api.approve(post.id) : await api.reject(post.id);
      onChange(updated);
      toast(choice === "approve" ? (post.scheduled_for ? "Approved for its time" : "Approved, posting now") : "Rejected", choice === "approve" ? "ok" : "info");
    } catch (caught) {
      setError(caught);
    }
    setBusy("");
  }
  return (
    <div className="flex flex-col gap-4 border-l-2 border-signal bg-signal/5 p-5">
      <p className="flex items-center gap-2.5 text-ink">
        <span aria-hidden="true" className="live-dot text-signal" data-live="true" />
        {post.scheduled_for ? "Ready for you. Once approved, it posts at its time." : "Ready for you. Once approved, it posts straight away."}
      </p>
      <div className="flex flex-wrap gap-2">
        <Button busy={busy === "approve"} onClick={() => decide("approve")} icon="check">
          {post.scheduled_for ? "Approve for its time" : "Approve and post"}
        </Button>
        <Button variant="danger" busy={busy === "reject"} onClick={() => decide("reject")} icon="close">
          Reject
        </Button>
      </div>
      <ErrorNote error={error} />
    </div>
  );
}

function PostSkeleton() {
  return (
    <div aria-hidden="true">
      <span className="skeleton block h-5 w-24" />
      <span className="skeleton mt-8 block h-12 w-3/4" />
      <span className="skeleton mt-4 block h-4 w-1/3" />
      <div className="mt-12 grid gap-12 lg:grid-cols-[minmax(0,26rem)_1fr]">
        <span className="skeleton block aspect-[4/5] rounded-lg" />
        <div className="flex flex-col gap-3">
          {[90, 80, 95, 60].map((width, index) => (
            <span key={width} className="skeleton block h-4" style={{ width: `${width}%`, animationDelay: `${index * 100}ms` }} />
          ))}
        </div>
      </div>
    </div>
  );
}

export default function PostPage() {
  const { id } = useParams<{ id: string }>();
  const { user } = useSession();
  const toast = useToast();
  const [post, setPost] = useState<PostDetail | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [editing, setEditing] = useState(false);

  const load = useCallback(() => api.post(id).then(setPost).catch(setError), [id]);

  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    if (!post || !changesSoon(post)) return;
    const timer = setTimeout(load, 3000);
    return () => clearTimeout(timer);
  }, [post, load]);

  if (error) return <ErrorNote error={error} />;
  if (!post) {
    return (
      <>
        <span role="status" className="sr-only">Loading…</span>
        <PostSkeleton />
      </>
    );
  }
  const version = shownVersion(post);
  const working = isInProgress(post.status);

  return (
    <article>
      <BackLink href="/app/posts">All posts</BackLink>
      <header className="mt-4 flex flex-col gap-5 border-b border-ink/12 pb-7">
        <div className="flex flex-wrap items-center gap-3">
          <StatusBadge status={post.status} />
          {post.format !== "news" && (
            <span className="inline-flex items-center gap-1.5 text-sm text-ink">
              <Icon name="layers" className="size-4 text-signal" />
              {post.format === "roundup" ? "Roundup of GitHub repositories" : GUIDE_KIND_LABELS[version?.guide_kind || "sheet"]}
            </span>
          )}
          {post.demo_mode && (
            <span className="inline-flex items-center gap-1.5 text-sm">
              <Icon name="info" className="size-4" />
              Demo mode: made from fictional demo news
            </span>
          )}
        </div>
        <h1 key={version?.number ?? 0} className="page-in max-w-4xl text-headline text-ink">
          {version?.headline ?? `${post.topic_name ?? "Post"} for ${post.plan_name}`}
          {version?.subhead && <span className="block text-body">{version.subhead}</span>}
        </h1>
        <p className="flex flex-wrap items-center gap-x-2 gap-y-1">
          <Icon name="plans" className="size-4 text-signal" />
          {post.plan_name}
          {post.scheduled_for && (
            <>
              <span aria-hidden="true" className="mx-1 h-4 w-px bg-ink/20" />
              <Icon name="clock" className="size-4 text-signal" />
              posts {formatWhen(post.scheduled_for, user?.timezone)}
            </>
          )}
        </p>
        <PipelineTrack status={post.status} />
        {post.status_reason && (
          <p className="nudge-in flex items-start gap-2.5 text-ink">
            <Icon name="info" className="mt-0.5 size-[1.1rem] text-signal" />
            {post.status_reason}
          </p>
        )}
      </header>

      <div className="mt-10 grid gap-12 lg:grid-cols-[minmax(0,26rem)_1fr]">
        <div className="flex flex-col gap-6 lg:sticky lg:top-8 lg:self-start">
          {post.slide_urls.length > 0 ? (
            <>
              <SlideGallery key={post.versions.length} slideUrls={post.slide_urls} headline={version?.headline ?? "Post"} />
              <details className="group border-t border-ink/10">
                <summary className="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3 py-2 text-ink [&::-webkit-details-marker]:hidden">
                  The one image for X, Facebook and Buffer
                  <Icon name="chevronDown" className="size-4 transition-transform duration-300 group-open:rotate-180" />
                </summary>
                <div className="drop-in mt-2">
                  <PosterImage postId={post.id} version={post.versions.length} alt={`Square image: ${version?.headline ?? "Poster"}`} />
                </div>
              </details>
            </>
          ) : post.poster_url ? (
            <PosterImage postId={post.id} version={post.versions.length} alt={version?.headline ?? "Poster"} />
          ) : (
            <PressPlaceholder working={working} />
          )}
          {post.article && (
            <p className="flex items-start gap-2.5 text-sm">
              <Icon name="news" className="mt-0.5 size-4 shrink-0 text-signal" />
              <span>
                Based on{" "}
                <a href={post.article.url} target="_blank" rel="noreferrer" className="text-ink underline decoration-ink/30 underline-offset-4 transition-colors hover:decoration-ink">
                  {post.article.title}
                </a>{" "}
                ({post.article.source_name})
              </span>
            </p>
          )}
        </div>
        <div className="flex flex-col gap-10">
          {version && !editing && (
            <section aria-label="Caption" key={version.number} className="page-in">
              <GuideContent version={version} />
              {version.points.length > 0 && (
                <ol className="stagger mb-7 flex flex-col gap-2.5">
                  {version.points.map((point, index) => (
                    <li key={index} className="flex gap-3.5 text-ink">
                      <span className="flex size-6 shrink-0 items-center justify-center bg-signal text-sm text-paper tabular-nums">{index + 1}</span>
                      <span className="pt-px">{point}</span>
                    </li>
                  ))}
                </ol>
              )}
              {(version.figure?.value || version.quote?.text || version.takeaway) && (
                <dl className="mb-7 grid grid-cols-[auto_1fr] gap-x-5 gap-y-3 border-y border-ink/10 py-4 text-sm">
                  {version.figure?.value && (
                    <>
                      <dt>Figure</dt>
                      <dd className="text-ink">
                        <span className="text-lg font-medium">{version.figure.value}</span> {version.figure.label}
                      </dd>
                    </>
                  )}
                  {version.quote?.text && (
                    <>
                      <dt>Quote</dt>
                      <dd className="text-ink">
                        “{version.quote.text}”{version.quote.speaker && ` — ${version.quote.speaker}`}
                      </dd>
                    </>
                  )}
                  {version.takeaway && (
                    <>
                      <dt>Takeaway</dt>
                      <dd className="text-ink">{version.takeaway}</dd>
                    </>
                  )}
                </dl>
              )}
              <p className="whitespace-pre-line text-lg text-ink [overflow-wrap:anywhere]">{version.caption}</p>
              {post.status === "awaiting_approval" && (
                <Button variant="quiet" className="mt-3" onClick={() => setEditing(true)} icon="pen">
                  Edit the wording
                </Button>
              )}
            </section>
          )}
          {version && editing && (
            <EditForm
              post={post}
              version={version}
              onCancel={() => setEditing(false)}
              onSaved={(saved) => {
                setPost(saved);
                setEditing(false);
                toast("Your version is saved");
              }}
            />
          )}
          {post.status === "awaiting_approval" && !editing && <Decision post={post} onChange={setPost} />}
          <section aria-labelledby="check">
            <SectionHeading id="check" icon="review">The check</SectionHeading>
            <div className="mt-5"><ReviewPanel review={version?.review ?? null} yourWords={version?.edited_by_user} guide={post.format !== "news"} /></div>
          </section>
          {post.publications.length > 0 && (
            <section aria-labelledby="where">
              <SectionHeading id="where" icon="send">Where it went</SectionHeading>
              <div className="mt-2"><Publications publications={post.publications} onChange={load} timeZone={user?.timezone} /></div>
            </section>
          )}
          {post.versions.length > 1 && (
            <section aria-labelledby="versions">
              <SectionHeading id="versions" icon="layers">Versions</SectionHeading>
              <div className="mt-2"><Versions versions={post.versions} /></div>
            </section>
          )}
          <details className="group border-t border-ink/10">
            <summary className="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3 py-2 text-ink [&::-webkit-details-marker]:hidden">
              How it was made (step log)
              <Icon name="chevronDown" className="size-4 transition-transform duration-300 group-open:rotate-180" />
            </summary>
            <div className="drop-in mt-2"><Steps steps={post.steps} /></div>
          </details>
        </div>
      </div>
    </article>
  );
}
