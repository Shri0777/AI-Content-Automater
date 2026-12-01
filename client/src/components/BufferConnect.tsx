"use client";

/*
 * Connect Buffer in two steps: paste your own Buffer API key, then choose
 * which of your Buffer channels to post to. The key is sent to our server,
 * stored encrypted, and never shown again.
 */

import { useState } from "react";

import { Button, ErrorNote, Field } from "@/components/ui";
import { api } from "@/lib/api";
import type { BufferChannel, SocialAccount } from "@/lib/types";

export function BufferConnect({ onLinked }: { onLinked: (accounts: SocialAccount[]) => void }) {
  const [apiKey, setApiKey] = useState("");
  const [channels, setChannels] = useState<BufferChannel[] | null>(null);
  const [chosen, setChosen] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  async function findChannels(event: React.FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const found = await api.bufferChannels(apiKey);
      setChannels(found);
      setChosen(found.map((channel) => channel.id));
    } catch (caught) {
      setError(caught);
    }
    setBusy(false);
  }

  async function connect() {
    setBusy(true);
    setError(null);
    try {
      onLinked(await api.linkBuffer(apiKey, chosen));
      setApiKey("");
      setChannels(null);
    } catch (caught) {
      setError(caught);
    }
    setBusy(false);
  }

  if (channels) {
    return (
      <div className="drop-in flex flex-col gap-3">
        <p>Choose the Buffer channels to post to:</p>
        {channels.map((channel) => {
          const on = chosen.includes(channel.id);
          return (
            <label
              key={channel.id}
              className={`flex cursor-pointer items-center gap-3 border p-3 transition-colors duration-200 ${on ? "border-ink bg-wash" : "border-ink/15 hover:border-ink/45"}`}
            >
              <input
                type="checkbox"
                checked={on}
                onChange={() => setChosen(on ? chosen.filter((id) => id !== channel.id) : [...chosen, channel.id])}
                className="size-5 accent-signal"
              />
              <span className="text-ink">{channel.name}</span>
              <span className="ml-auto bg-paper px-2 py-0.5 text-sm">{channel.network}</span>
            </label>
          );
        })}
        <ErrorNote error={error} />
        <div className="flex gap-2">
          <Button busy={busy} disabled={chosen.length === 0} onClick={connect} icon="link">
            Connect {chosen.length} channel{chosen.length === 1 ? "" : "s"}
          </Button>
          <Button variant="quiet" onClick={() => setChannels(null)}>Back</Button>
        </div>
      </div>
    );
  }

  return (
    <form onSubmit={findChannels} className="flex flex-col gap-4">
      <Field
        label="Your Buffer API key"
        name="buffer_key"
        type="password"
        autoComplete="new-password"
        required
        value={apiKey}
        onChange={(event) => setApiKey(event.target.value)}
        hint="In Buffer: Settings, then API, then create a key. It is stored encrypted."
      />
      <ErrorNote error={error} />
      <Button type="submit" busy={busy} className="self-start" icon="search">Find my channels</Button>
    </form>
  );
}
