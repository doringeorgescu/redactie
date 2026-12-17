export const metadata = { title: "Despre" };
export const revalidate = 3600;

function Block({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="card p-6">
      <h2 className="text-lg font-semibold tracking-tight">{title}</h2>
      <div className="mt-3 space-y-2 leading-relaxed text-muted">{children}</div>
    </section>
  );
}

export default function About() {
  return (
    <article className="max-w-3xl space-y-5">
      <h1 className="text-4xl font-extrabold tracking-tight md:text-5xl">Despre Pe Bune</h1>
      <p className="text-lg leading-relaxed text-muted">
        În fiecare dimineață, Pe Bune adună știri din 12 surse românești și le grupează după
        eveniment. Pentru fiecare poveste arată ce confirmă toate sursele, unde formulările diferă
        (cu citate), ce lipsește la fiecare și ce probleme concrete a găsit un detector automat.
        Este un proiect personal, necomercial, făcut pentru a învăța Google ADK.
      </p>
      <Block title="Ce poate face">
        <ul className="list-disc space-y-1 pl-5">
          <li>Compară formulări concrete și le leagă de articolul original.</li>
          <li>Verifică în cod că fiecare citat afișat apare în textul articolului.</li>
          <li>Numără câți proprietari diferiți acoperă povestea.</li>
        </ul>
      </Block>
      <Block title="Ce nu poate face">
        <ul className="list-disc space-y-1 pl-5">
          <li>Nu spune ce este adevărat sau fals. Semnalările sunt ipoteze, nu verdicte.</li>
          <li>
            Explicațiile semnalărilor sunt scrise de un model AI și nu sunt verificate automat: pot fi
            greșite sau exagerate. Doar citatul e verificat.
          </li>
          <li>Analizează doar începutul fiecărui articol, nu tot ce a publicat sursa.</li>
          <li>Nu măsoară orientarea politică a surselor; o semnalare nu înseamnă că sursa minte.</li>
        </ul>
      </Block>
      <Block title="Bara de orientare">
        <p>
          Culorile arată orientarea surselor care au acoperit povestea. Pentru majoritatea surselor nu
          există o bază verificabilă pentru o orientare stânga/dreapta, așa că apar ca „neîncadrate”
          (hașurat), nu sunt împărțite artificial între tabere.
        </p>
      </Block>
      <Block title="Drepturi de autor">
        <p>
          Site-ul afișează titluri, linkuri către sursă, citate scurte, imagini încărcate direct de pe
          site-urile surselor și analize proprii. Textele articolelor se folosesc intern, nu se publică.
        </p>
      </Block>
    </article>
  );
}
