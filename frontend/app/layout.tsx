import type { Metadata } from "next";

import Sidebar from "@/components/Sidebar";
import "./globals.css";

export const metadata: Metadata = {
  title: "Social Metrics Dashboard",
  description: "Personal analytics dashboard for social media profiles",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="font-brand text-textMain">
        <div className="mx-auto flex min-h-screen max-w-[1600px]">
          <Sidebar />
          <main className="w-full px-4 py-6 md:px-8 md:py-8">{children}</main>
        </div>
      </body>
    </html>
  );
}