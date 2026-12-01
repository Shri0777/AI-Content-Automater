"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { ArrowLink, Button, ErrorNote, Field } from "@/components/ui";
import { api } from "@/lib/api";
import { useSession } from "@/lib/session";

export default function LoginPage() {
  const router = useRouter();
  const { signIn } = useSession();
  const [error, setError] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true);
    setError(null);
    try {
      const result = await api.login(String(form.get("email")), String(form.get("password")));
      signIn(result.access, result.user);
      router.push("/app");
    } catch (caught) {
      setError(caught);
      setBusy(false);
    }
  }

  return (
    <>
      <h1 className="text-headline text-ink">Sign in</h1>
      <p className="mt-4 text-lg">Your posts, plans and approvals are where you left them.</p>
      <form onSubmit={handleSubmit} className="mt-10 flex flex-col gap-6">
        <Field label="Email" name="email" type="email" autoComplete="email" required />
        <Field label="Password" name="password" type="password" autoComplete="current-password" required revealable />
        <ErrorNote error={error} />
        <Button type="submit" busy={busy} trailing="arrowRight">
          Sign in
        </Button>
      </form>
      <div className="mt-8 flex flex-col gap-1 border-t border-ink/10 pt-6">
        <ArrowLink href="/recover">Forgot your password? Use a recovery code</ArrowLink>
        <ArrowLink href="/register">New here? Create an account</ArrowLink>
      </div>
    </>
  );
}
