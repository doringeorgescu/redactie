import type { Metadata } from "next";
import { Geist } from "next/font/google";
import Link from "next/link";
import "./globals.css";

const geist = Geist({ variable: "--font-geist-sans", subsets: ["latin", "latin-ext"] });

export const metadata: Metadata = {
  title: { default: "Pe Bune — aceeași știre, mai multe surse", template: "%s — Pe Bune" },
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
  { href: "/azi", label: "Azi" },
  { href: "/arhiva", label: "Arhivă" },
  { href: "/blindspots", label: "Blindspots" },
  { href: "/sources", label: "Surse" },
  { href: "/about", label: "Despre" },
];

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="ro" className={`${geist.variable} h-full`}>
      <body className="flex min-h-full flex-col">
        <header className="sticky top-3 z-30 px-3">
          <nav className="glass glass-sticky mx-auto flex h-[3.25rem] max-w-5xl items-center justify-between rounded-full pl-4 pr-1.5 shadow-sm sm:pl-5 sm:pr-2">
            <Link href="/" className="flex shrink-0 items-center gap-2 sm:gap-2.5" aria-label="Pe Bune, prima pagină">
              <picture>
                <source media="(prefers-color-scheme: dark)" srcSet="/logo-mark-dark.png" />
                <img src="/logo-mark-light.png" alt="" width={29} height={34} className="h-[30px] w-auto sm:h-[34px]" />
              </picture>
              <span className="whitespace-nowrap text-base font-extrabold tracking-tight sm:text-lg">pe bune</span>
            </Link>
            {/* Pe ecrane înguste meniul se derulează orizontal, în loc să iasă din antet. */}
            <ul className="flex min-w-0 items-center overflow-x-auto [scrollbar-width:none] sm:gap-1 [&::-webkit-scrollbar]:hidden">
              {NAV.map((n) => (
                <li key={n.href}>
                  <Link href={n.href} className="pill whitespace-nowrap !px-2 !text-xs sm:!px-3.5 sm:!text-[0.8125rem]">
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
