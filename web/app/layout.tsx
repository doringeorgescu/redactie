import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "Redacția — aceeași știre, mai multe surse",
  description:
    "Cum raportează aceeași poveste surse românești diferite: ce confirmă toate, unde diferă, ce lipsește.",
};

const NAV = [
  { href: "/", label: "Azi" },
  { href: "/blindspots", label: "Blindspots" },
  { href: "/sources", label: "Surse" },
  { href: "/about", label: "Despre" },
];

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="ro" className="h-full antialiased">
      <body className="min-h-full flex flex-col">
        <header className="border-b border-stone-200 dark:border-stone-800">
          <nav className="mx-auto flex max-w-3xl items-baseline justify-between px-4 py-4">
            <Link href="/" className="text-lg font-bold tracking-tight">
              REDACȚIA
            </Link>
            <ul className="flex gap-4 text-sm">
              {NAV.map((n) => (
                <li key={n.href}>
                  <Link href={n.href} className="hover:underline">
                    {n.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        </header>
        <main className="mx-auto w-full max-w-3xl flex-1 px-4 py-8">{children}</main>
        <footer className="border-t border-stone-200 px-4 py-6 text-center text-xs text-stone-500 dark:border-stone-800">
          Analiză generată automat de modele AI; poate conține greșeli. Proiect personal,
          necomercial. Textele articolelor aparțin surselor.
        </footer>
      </body>
    </html>
  );
}
