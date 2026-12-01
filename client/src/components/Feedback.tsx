"use client";

/*
 * Feedback that floats above the page:
 * - toasts: a short line that says an action worked ("Key saved"), slides up
 *   in the corner and leaves on its own after a few seconds;
 * - confirm: asks before something that cannot be undone, in a real modal
 *   <dialog> (focus stays inside, Escape cancels) instead of the browser's
 *   plain window.confirm.
 */

import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";

import { DrawnCheck, Icon } from "@/components/Icon";

type Tone = "ok" | "error" | "info";
type Toast = { id: number; text: string; tone: Tone };
type ConfirmRequest = { title: string; body?: string; confirmLabel: string; danger?: boolean };

const ToastContext = createContext<(text: string, tone?: Tone) => void>(() => undefined);
const ConfirmContext = createContext<(request: ConfirmRequest) => Promise<boolean>>(() => Promise.resolve(false));

const TOAST_MS = 4200;

function ToastItem({ toast, onDismiss }: { toast: Toast; onDismiss: () => void }) {
  return (
    <div className="float-in pointer-events-auto flex w-full items-center gap-3 bg-night py-3 pr-2 pl-4 text-paper shadow-float sm:w-auto sm:min-w-72 sm:max-w-md">
      {toast.tone === "ok" && <DrawnCheck className="size-5 text-[#7ee2a8]" />}
      {toast.tone === "error" && <Icon name="alert" className="size-5 text-[#ff8a9b]" />}
      {toast.tone === "info" && <Icon name="info" className="size-5 text-[#9fb2ff]" />}
      <p className="flex-1">{toast.text}</p>
      <button
        type="button"
        onClick={onDismiss}
        aria-label="Dismiss message"
        className="flex size-9 items-center justify-center text-paper/70 transition-colors hover:bg-paper/10 hover:text-paper"
      >
        <Icon name="close" className="size-4" />
      </button>
    </div>
  );
}

function ConfirmDialog({ request, onAnswer }: { request: ConfirmRequest | null; onAnswer: (yes: boolean) => void }) {
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    if (request && dialog.current && !dialog.current.open) dialog.current.showModal();
    if (!request && dialog.current?.open) dialog.current.close();
  }, [request]);

  return (
    <dialog
      ref={dialog}
      aria-labelledby="confirm-title"
      aria-describedby={request?.body ? "confirm-body" : undefined}
      onClose={() => onAnswer(false)}
      className="m-auto w-[calc(100%-2rem)] max-w-md bg-paper p-0 text-body shadow-float"
    >
      {request && (
        <div className="p-6 sm:p-7">
          <span
            className={`flex size-11 items-center justify-center ${request.danger ? "bg-danger/10 text-danger" : "bg-signal/10 text-signal"}`}
          >
            <Icon name={request.danger ? "alert" : "info"} className="size-5" />
          </span>
          <h2 id="confirm-title" className="mt-5 text-title text-ink">
            {request.title}
          </h2>
          {request.body && (
            <p id="confirm-body" className="mt-2">
              {request.body}
            </p>
          )}
          <div className="mt-7 flex flex-wrap justify-end gap-2">
            <button
              type="button"
              autoFocus
              onClick={() => onAnswer(false)}
              className="min-h-11 border border-ink/25 px-5 text-ink transition-colors hover:border-ink hover:bg-wash"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={() => onAnswer(true)}
              className={`min-h-11 px-5 text-paper transition-colors ${request.danger ? "bg-danger hover:bg-[#a00d25]" : "bg-signal hover:bg-ink"}`}
            >
              {request.confirmLabel}
            </button>
          </div>
        </div>
      )}
    </dialog>
  );
}

export function FeedbackProvider({ children }: { children: React.ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);
  const [request, setRequest] = useState<ConfirmRequest | null>(null);
  const answer = useRef<((yes: boolean) => void) | null>(null);
  const nextId = useRef(1);

  const dismiss = useCallback((id: number) => setToasts((current) => current.filter((toast) => toast.id !== id)), []);

  const toast = useCallback(
    (text: string, tone: Tone = "ok") => {
      const id = nextId.current++;
      setToasts((current) => [...current.slice(-2), { id, text, tone }]);
      window.setTimeout(() => dismiss(id), TOAST_MS);
    },
    [dismiss],
  );

  const confirm = useCallback(
    (asked: ConfirmRequest) =>
      new Promise<boolean>((resolve) => {
        answer.current?.(false);
        answer.current = resolve;
        setRequest(asked);
      }),
    [],
  );

  const onAnswer = useCallback((yes: boolean) => {
    const resolve = answer.current;
    answer.current = null;
    setRequest(null);
    resolve?.(yes);
  }, []);

  return (
    <ToastContext.Provider value={toast}>
      <ConfirmContext.Provider value={confirm}>
        {children}
        <ConfirmDialog request={request} onAnswer={onAnswer} />
        <div
          role="status"
          aria-live="polite"
          className="pointer-events-none fixed inset-x-4 bottom-4 z-[70] flex flex-col items-end gap-2 sm:inset-x-auto sm:right-6 sm:bottom-6"
        >
          {toasts.map((item) => (
            <ToastItem key={item.id} toast={item} onDismiss={() => dismiss(item.id)} />
          ))}
        </div>
      </ConfirmContext.Provider>
    </ToastContext.Provider>
  );
}

/** Show a short message: toast("Key saved"), toast("Could not save", "error"). */
export function useToast() {
  return useContext(ToastContext);
}

/** Ask before something that cannot be undone; resolves true if they agree. */
export function useConfirm() {
  return useContext(ConfirmContext);
}
