import { safeUrl } from "@/lib/format";

// Linkurile către site-urile surselor se deschid mereu în tab nou.
export default function ExtLink({
  href,
  className,
  children,
}: {
  href: string;
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <a href={safeUrl(href)} target="_blank" rel="noopener noreferrer" className={className}>
      {children}
    </a>
  );
}
