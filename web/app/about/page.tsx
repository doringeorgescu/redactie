export const revalidate = 3600;

export default function About() {
  return (
    <article className="space-y-4 text-stone-700 dark:text-stone-300">
      <h1 className="text-3xl font-bold text-stone-900 dark:text-stone-100">Despre</h1>
      <p>
        Redacția adună în fiecare dimineață știri din 12 surse românești, le grupează după
        eveniment și, pentru fiecare poveste, arată ce confirmă toate sursele, unde formulările
        diferă (cu citate), ce lipsește la fiecare și ce probleme concrete a găsit un detector
        automat. Este un proiect personal, necomercial, făcut pentru a învăța Google ADK.
      </p>
      <h2 className="pt-2 text-xl font-semibold text-stone-900 dark:text-stone-100">Ce poate face</h2>
      <ul className="list-disc space-y-1 pl-5">
        <li>Compară formulări concrete și le leagă de articolul original.</li>
        <li>Verifică în cod că fiecare citat afișat apare în textul articolului.</li>
        <li>Numără câți proprietari diferiți acoperă povestea.</li>
      </ul>
      <h2 className="pt-2 text-xl font-semibold text-stone-900 dark:text-stone-100">Ce nu poate face</h2>
      <ul className="list-disc space-y-1 pl-5">
        <li>Nu spune ce este adevărat sau fals. Semnalările sunt ipoteze, nu verdicte.</li>
        <li>
          Explicațiile semnalărilor sunt scrise de un model AI și nu sunt verificate automat:
          pot fi greșite sau exagerate. Doar citatul e verificat.
        </li>
        <li>Analizează doar începutul fiecărui articol, nu tot ce a publicat sursa.</li>
        <li>Nu măsoară orientarea politică a surselor; o semnalare nu înseamnă că sursa minte.</li>
      </ul>
      <h2 className="pt-2 text-xl font-semibold text-stone-900 dark:text-stone-100">Drepturi de autor</h2>
      <p>
        Site-ul afișează doar titluri, linkuri către sursă, citate scurte și analize proprii.
        Textele articolelor se folosesc intern, nu se publică.
      </p>
    </article>
  );
}
