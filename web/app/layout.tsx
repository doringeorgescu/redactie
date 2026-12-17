import type { Metadata } from "next";
import { Geist } from "next/font/google";
import Link from "next/link";
import "./globals.css";

const geist = Geist({ variable: "--font-geist-sans", subsets: ["latin", "latin-ext"] });

export const metadata: Metadata = {
  title: "Pe Bune — aceeași știre, mai multe surse",
  description:
    "Cum raportează aceeași poveste surse românești diferite: partea comună, unde diferă, ce lipsește.",
  openGraph: {
    title: "Pe Bune — aceeași știre, mai multe surse",
    description: "Partea comună, unde diferă, ce lipsește.",
    images: [{ url: "/og.png", width: 1200, height: 1200 }],
    locale: "ro_RO",
  },
};

const NAV = [
  { href: "/", label: "Azi" },
  { href: "/blindspots", label: "Blindspots" },
  { href: "/sources", label: "Surse" },
  { href: "/about", label: "Despre" },
];

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="ro" className={`${geist.variable} h-full`}>
      <body className="flex min-h-full flex-col">
        <header className="sticky top-3 z-30 px-3">
          <nav className="glass mx-auto flex max-w-5xl items-center justify-between rounded-full py-2 pl-5 pr-2 shadow-sm">
            <Link href="/" className="flex items-center gap-2.5" aria-label="Pe Bune, prima pagină">
              <picture>
                <source media="(prefers-color-scheme: dark)" srcSet="/logo-mark-dark.png" />
                <img src="/logo-mark-light.png" alt="" width={29} height={34} className="h-[34px] w-auto" />
              </picture>
              <span className="text-lg font-extrabold tracking-tight">pe bune</span>
            </Link>
            <ul className="flex items-center gap-1">
              {NAV.map((n) => (
                <li key={n.href}>
                  <Link href={n.href} className="pill !px-2.5 sm:!px-3.5">
                    {n.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        </header>
        <main className="mx-auto w-full max-w-5xl flex-1 px-4 pb-16 pt-10">{children}</main>
        <footer className="px-4 pb-8">
          <p className="card mx-auto max-w-5xl rounded-2xl px-5 py-4 text-center text-xs leading-relaxed text-muted">
            Analiză generată automat de modele AI; poate conține greșeli. Pe Bune este un proiect personal,
            necomercial. Titlurile, imaginile și textele aparțin surselor și duc către articolul original.
          </p>
        </footer>
      </body>
    </html>
  );
}
