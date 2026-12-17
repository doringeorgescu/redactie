import { notFound } from "next/navigation";
import DigestView from "@/components/DigestView";
import { getDigest, mayExistDigest } from "@/lib/data";
import { formatDate } from "@/lib/format";

export const revalidate = 3600;
export const dynamicParams = true;

export function generateStaticParams() {
  return [];
}

export async function generateMetadata({ params }: { params: Promise<{ date: string }> }) {
  const { date } = await params;
  return { title: /^\d{4}-\d{2}-\d{2}$/.test(date) ? formatDate(date) : "Arhivă" };
}

export default async function Day({ params }: { params: Promise<{ date: string }> }) {
  const { date } = await params;
  // Data vine din URL: o acceptăm doar în forma AAAA-LL-ZZ.
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) notFound();
  if (!(await mayExistDigest(date))) notFound();
  const digest = await getDigest(date);
  if (!digest) notFound();
  return <DigestView runDate={digest.run_date} data={digest.data} nav />;
}
