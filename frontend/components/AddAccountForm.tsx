"use client";

import { FormEvent, useState } from "react";

import { addAccount } from "@/lib/api";

type Props = {
  onAdded: () => Promise<void> | void;
};

function toRuError(message: string) {
  if (message === "Empty URL") return "Ссылка не может быть пустой";
  if (message === "Invalid URL") return "Некорректный URL";
  if (message === "Unsupported platform") return "Платформа не поддерживается";
  if (message === "Account already exists") return "Этот аккаунт уже добавлен";
  return message;
}

export default function AddAccountForm({ onAdded }: Props) {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);

    if (!url.trim()) {
      setError("Ссылка не может быть пустой");
      return;
    }

    try {
      setLoading(true);
      await addAccount(url.trim());
      setUrl("");
      await onAdded();
    } catch (err) {
      const message = err instanceof Error ? err.message : "Не удалось добавить аккаунт";
      setError(toRuError(message));
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="soft-card rounded-xl2 border border-line bg-panel p-4 shadow-panel">
      <label className="mb-2 block text-sm text-textDim">Добавить ссылку на соцпрофиль</label>
      <div className="flex flex-col gap-3 md:flex-row">
        <input
          type="url"
          value={url}
          onChange={(event) => setUrl(event.target.value)}
          placeholder="https://www.youtube.com/@example"
          className="w-full rounded-xl border border-line bg-panelSoft px-4 py-2 text-sm text-textMain outline-none ring-accent/40 placeholder:text-textDim focus:ring"
        />
        <button
          type="submit"
          disabled={loading}
          className="soft-button rounded-xl bg-accent px-4 py-2 text-sm font-semibold text-bg hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-70"
        >
          {loading ? "Добавление..." : "Добавить"}
        </button>
      </div>
      {error ? <p className="mt-3 text-sm text-red-400">{error}</p> : null}
    </form>
  );
}
