import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Predictive AgentMesh | Eliminate Decision Fatigue",
  description: "A proactive AI negotiation ecosystem.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={`${inter.className} min-h-screen bg-neutral-50 selection:bg-black selection:text-white`}>
        <nav className="fixed top-0 w-full border-b border-neutral-200 bg-white/80 backdrop-blur-md z-50">
          <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
            <div className="font-bold text-lg tracking-tight">AgentMesh</div>
            <div className="flex gap-4 text-sm font-medium">
              <a href="/dashboard" className="text-neutral-600 hover:text-black transition">Dashboard</a>
            </div>
          </div>
        </nav>
        <main className="pt-16">
          {children}
        </main>
      </body>
    </html>
  );
}
