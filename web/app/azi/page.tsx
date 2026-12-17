import DigestView from "@/components/DigestView";
import { getLatestDigest } from "@/lib/data";

export const revalidate = 3600;
export const metadata = { title: "Azi" };

export default async function Home() {
  const digest = await getLatestDigest();
  if (!digest) return <p>Încă nu există nicio analiză.</p>;
  return <DigestView runDate={digest.run_date} data={digest.data} nav />;
}
