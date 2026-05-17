"use client";

import { useCallback, useEffect, useState } from "react";

import AccountCard from "@/components/AccountCard";
import AddAccountForm from "@/components/AddAccountForm";
import { getAccounts } from "@/lib/api";
import { Platform, SocialAccount } from "@/lib/types";

type Filter = "all" | Platform;

export default function AccountsPage() {
  const [filter, setFilter] = useState<Filter>("all");
  const [accounts, setAccounts] = useState<SocialAccount[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadAccounts = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getAccounts(filter === "all" ? undefined : filter);
      setAccounts(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось загрузить аккаунты");
    } finally {
      setLoading(false);
    }
  }, [filter]);

  useEffect(() => {
    void loadAccounts();
  }, [loadAccounts]);

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-textMain md:text-3xl">Аккаунты</h1>
        <p className="mt-2 text-sm text-textDim">Управление подключенными профилями и просмотр актуальных метрик.</p>
      </header>

      <AddAccountForm onAdded={loadAccounts} />

      <section className="flex flex-wrap gap-2">
        {([
          { key: "all", label: "Все" },
          { key: "youtube", label: "YouTube" },
          { key: "tiktok", label: "TikTok" },
          { key: "instagram", label: "Instagram" },
        ] as const).map((item) => (
          <button
            key={item.key}
            onClick={() => setFilter(item.key)}
            className={`soft-button rounded-lg px-3 py-2 text-sm ${
              filter === item.key ? "bg-accent text-bg" : "bg-panel text-textDim hover:text-textMain"
            }`}
          >
            {item.label}
          </button>
        ))}
      </section>

      {loading ? <p className="text-sm text-textDim">Загрузка аккаунтов...</p> : null}
      {error ? <p className="text-sm text-red-400">{error}</p> : null}

      {accounts.length === 0 && !loading ? (
        <div className="rounded-xl2 border border-dashed border-line bg-panel p-6 text-sm text-textDim">
          Пока нет подключенных аккаунтов. Добавь первую ссылку выше.
        </div>
      ) : null}

      <section className="space-y-3">
        {accounts.map((account) => (
          <AccountCard key={account.id} account={account} onDeleted={loadAccounts} />
        ))}
      </section>
    </div>
  );
}
