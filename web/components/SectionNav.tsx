"use client";

import { useEffect, useRef, useState } from "react";

type Item = { id: string; label: string };

// Meniul de secțiuni: urmărește unde ești în pagină și derulează singur stânga/dreapta
// ca butonul activ să rămână vizibil (important pe telefon, unde meniul nu încape).
export default function SectionNav({ items }: { items: Item[] }) {
  const [active, setActive] = useState(items[0]?.id);
  const bar = useRef<HTMLElement>(null);

  useEffect(() => {
    let frame = 0;
    const update = () => {
      frame = 0;
      // Secțiunea activă = ultima al cărei început a trecut de sub meniurile lipicioase.
      let current = items[0]?.id;
      for (const item of items) {
        const el = document.getElementById(item.id);
        if (el && el.getBoundingClientRect().top <= 170) current = item.id;
      }
      // La finalul paginii ultima secțiune e scurtă și nu mai ajunge sus.
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) {
        current = items[items.length - 1].id;
      }
      setActive(current);
    };
    const onScroll = () => {
      if (!frame) frame = requestAnimationFrame(update);
    };
    update();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    return () => {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
      if (frame) cancelAnimationFrame(frame);
    };
  }, [items]);

  useEffect(() => {
    const container = bar.current;
    const pill = container?.querySelector<HTMLElement>(`[data-id="${active}"]`);
    if (!container || !pill) return;
    // scrollTo pe container, nu scrollIntoView: nu vrem să mișcăm și pagina.
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    container.scrollTo({
      left: pill.offsetLeft - (container.clientWidth - pill.offsetWidth) / 2,
      behavior: reduce ? "auto" : "smooth",
    });
  }, [active]);

  return (
    <nav
      ref={bar}
      aria-label="Secțiuni"
      className="glass glass-sticky sticky top-[4.5rem] z-20 -mx-1 mt-6 flex gap-1 overflow-x-auto rounded-full p-1.5 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden"
    >
      {items.map((item) => (
        <a
          key={item.id}
          href={`#${item.id}`}
          data-id={item.id}
          aria-current={active === item.id ? "true" : undefined}
          className={`pill shrink-0 ${
            active === item.id ? "bg-foreground text-background" : "text-muted"
          }`}
        >
          {item.label}
        </a>
      ))}
    </nav>
  );
}
