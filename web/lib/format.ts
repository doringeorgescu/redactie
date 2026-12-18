export const CATEGORY_LABELS: Record<string, string> = {
  titlu_vs_continut: "Titlu vs. conținut",
  cifra_fara_sursa: "Cifră fără sursă",
  sursa_anonima_unica: "Sursă anonimă unică",
  limbaj_incarcat: "Limbaj încărcat",
  contrazis_de_alte_surse: "Contrazis de alte surse",
  neverificabil: "Neverificabil",
};

export const SEVERITY_LABELS = { low: "mică", medium: "medie", high: "mare" } as const;

export function formatDate(iso: string) {
  return new Date(iso + "T12:00:00Z").toLocaleDateString("ro-RO", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "Europe/Bucharest",
  });
}

// Pe site apar doar citate scurte, chiar dacă modelul a dat unele mai lungi.
export function shortQuote(text: string, maxWords = 30) {
  const words = text.split(/\s+/);
  return words.length <= maxWords ? text : words.slice(0, maxWords).join(" ") + " […]";
}

// Linkurile vin din baza de date; afișăm doar http(s).
export function safeUrl(url: string) {
  return /^https?:\/\//.test(url) ? url : "#";
}

export const LEAN_LABELS: Record<string, string> = {
  stanga: "Stânga",
  "centru-stanga": "Centru-stânga",
  centru: "Centru",
  "centru-dreapta": "Centru-dreapta",
  dreapta: "Dreapta",
  necunoscut: "Neîncadrată",
};
