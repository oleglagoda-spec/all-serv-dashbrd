"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const navItems = [
  { href: "/dashboard", label: "Дашборд" },
  { href: "/platform/youtube", label: "YouTube" },
  { href: "/platform/tiktok", label: "TikTok" },
  { href: "/platform/instagram", label: "Instagram" },
  { href: "/accounts", label: "Аккаунты" },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="sticky top-0 h-screen w-full max-w-[260px] border-r border-line bg-panel/80 px-5 py-8 backdrop-blur">
      <div className="mb-8">
        <p className="text-xs uppercase tracking-[0.2em] text-textDim">Личная аналитика</p>
        <h1 className="mt-2 text-xl font-semibold text-textMain">Social Metrics</h1>
      </div>
      <nav className="space-y-2">
        {navItems.map((item) => {
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`soft-button block rounded-xl px-4 py-3 text-sm ${
                active
                  ? "bg-accent/15 text-accent shadow-panel"
                  : "text-textDim hover:bg-panelSoft hover:text-textMain"
              }`}
            >
              {item.label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
