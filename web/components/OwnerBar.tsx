// Câte dintre proprietarii monitorizați acoperă povestea. Culori neutre, nu partizane.
export default function OwnerBar({ owners, total }: { owners: number; total: number }) {
  return (
    <div
      className="flex gap-0.5"
      role="img"
      aria-label={`${owners} proprietari diferiți din ${total} monitorizați`}
    >
      {Array.from({ length: total }, (_, i) => (
        <span
          key={i}
          className={`h-2 flex-1 rounded-sm ${i < owners ? "bg-stone-700 dark:bg-stone-300" : "bg-stone-200 dark:bg-stone-800"}`}
        />
      ))}
    </div>
  );
}
