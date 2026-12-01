"use client";

import { useCallback, useEffect, useState } from "react";

import { BufferConnect } from "@/components/BufferConnect";
import { DirectConnect } from "@/components/DirectConnect";
import { useConfirm, useToast } from "@/components/Feedback";
import { Icon } from "@/components/Icon";
import { Button, Empty, ErrorNote, PageHeader, Panel, SectionHeading, SkeletonList } from "@/components/ui";
import { api } from "@/lib/api";
import { formatWhen } from "@/lib/format";
import { useSession } from "@/lib/session";
import type { Platform, SocialAccount } from "@/lib/types";

function AccountRow({ account, onRemoved }: { account: SocialAccount; onRemoved: () => void }) {
  const { user } = useSession();
  const confirm = useConfirm();
  const toast = useToast();
  const [busy, setBusy] = useState(false);
  async function remove() {
    const yes = await confirm({
      title: `Disconnect ${account.display_name}?`,
      body: "Posts will stop going there. You can connect it again later.",
      confirmLabel: "Disconnect",
      danger: true,
    });
    if (!yes) return;
    setBusy(true);
    await api.unlink(account.id).catch(() => undefined);
    toast(`${account.display_name} disconnected`, "info");
    onRemoved();
  }
  const active = account.status === "active";
  return (
    <li className="flex items-start gap-4 border-b border-ink/8 py-4">
      <span aria-hidden="true" className={`flex size-10 shrink-0 items-center justify-center text-lg ${active ? "bg-ink text-paper" : "bg-caution/10 text-caution"}`}>
        {account.display_name.charAt(0).toUpperCase()}
      </span>
      <div className="min-w-0 flex-1">
        <p className="text-ink">{account.display_name}</p>
        {active ? (
          <p className="mt-0.5 flex items-center gap-2 text-sm text-ok">
            <span aria-hidden="true" className="live-dot size-1.5" />
            {account.link_expires_at ? `Connected until ${formatWhen(account.link_expires_at, user?.timezone)}` : "Connected"}
          </p>
        ) : (
          <p className="mt-0.5 flex items-start gap-1.5 text-sm text-caution">
            <Icon name="alert" className="mt-0.5 size-3.5" />
            Needs reconnecting{account.last_error ? `: ${account.last_error}` : ""}
          </p>
        )}
      </div>
      <Button variant="quiet" busy={busy} onClick={remove} className="shrink-0">
        Disconnect
      </Button>
    </li>
  );
}

export default function AccountsPage() {
  const toast = useToast();
  const [accounts, setAccounts] = useState<SocialAccount[] | null>(null);
  const [platforms, setPlatforms] = useState<Platform[]>([]);
  const [error, setError] = useState<unknown>(null);
  const [demoBusy, setDemoBusy] = useState(false);

  const load = useCallback(() => {
    api.accounts().then(setAccounts).catch(setError);
    api.platforms().then(setPlatforms).catch(setError);
  }, []);

  useEffect(load, [load]);

  const demo = platforms.find((platform) => platform.platform === "demo");
  const direct = platforms.filter((platform) => platform.link_method === "oauth");

  async function linkDemo() {
    setDemoBusy(true);
    const linked = await api.linkDemo().catch((caught) => {
      setError(caught);
      return null;
    });
    if (linked) toast(`${linked.display_name} added`);
    setDemoBusy(false);
    load();
  }

  return (
    <>
      <PageHeader title="Social accounts" intro="Where your posts go. Connect Buffer with your own key, or a platform directly." />
      <ErrorNote error={error} />
      <div className="mt-10 grid gap-14 xl:grid-cols-2">
        <section aria-labelledby="connected">
          <SectionHeading
            id="connected"
            icon="link"
            action={accounts && accounts.length > 0 ? <span className="text-sm tabular-nums">{accounts.length} connected</span> : undefined}
          >
            Connected
          </SectionHeading>
          {!accounts && <SkeletonList rows={2} label="Loading accounts" />}
          {accounts?.length === 0 && (
            <div className="mt-5">
              <Empty title="Nothing connected yet" icon="accounts">
                <p>Connect Buffer to post to the networks you use there.</p>
              </Empty>
            </div>
          )}
          {accounts && accounts.length > 0 && (
            <ul className="stagger">{accounts.map((account) => <AccountRow key={account.id} account={account} onRemoved={load} />)}</ul>
          )}
        </section>
        <div className="flex flex-col gap-12">
          <Panel as="section" aria-labelledby="buffer">
            <h2 id="buffer" className="mb-5 flex items-center gap-2.5 text-title text-ink">
              <Icon name="layers" className="size-5 text-signal" />
              Buffer
            </h2>
            <BufferConnect onLinked={(linked) => { toast(linked.length === 1 ? "1 channel connected" : `${linked.length} channels connected`); load(); }} />
          </Panel>
          {direct.length > 0 && (
            <section aria-labelledby="direct">
              <SectionHeading id="direct" icon="arrowUpRight">Connect directly</SectionHeading>
              <p className="mt-4">Each platform only lets a registered app post for you, so you set up your own app once, then connect.</p>
              <ul className="stagger mt-2">{direct.map((platform) => <DirectConnect key={platform.platform} platform={platform} onChange={load} />)}</ul>
            </section>
          )}
          {demo?.ready && (
            <Panel as="section" aria-labelledby="demo" className="border-dashed bg-wash">
              <h2 id="demo" className="flex items-center gap-2.5 text-title text-ink">
                <Icon name="spark" className="size-5 text-signal" />
                Demo network
              </h2>
              <p className="mt-3">A pretend account that records posts without sending them anywhere. Demo mode only.</p>
              <Button variant="secondary" className="mt-5" busy={demoBusy} onClick={linkDemo} icon="plus">Add a demo account</Button>
            </Panel>
          )}
        </div>
      </div>
    </>
  );
}
