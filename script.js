const $ = id => document.getElementById(id);
const search = $("search"), area = $("area"), city = $("city");
const groups = [
  ["Wirtschaft & Büro", /wirtschaft|büro|buero|kaufm|verwaltung|bank|versicher|steuer|finanz|management|handel|verkauf|retail|marketing|logistik/i],
  ["IT & Technik", /informat|\bit\b|software|elektron|technik|mechatron|digital|programm|computer/i],
  ["Gesundheit & Soziales", /gesund|pflege|medizin|arzt|ärzt|sozial|erzieh|therap|kranken|apotheke/i],
  ["Handwerk & Industrie", /handwerk|industrie|mechanik|werkstatt|schreiner|metall|produktion|kfz|automobil|bau|elektroniker/i],
  ["Medien & Design", /medien|design|grafik|fotograf|journal|gestaltung|film|kommunikation/i],
  ["Recht & Verwaltung", /recht|anwalt|kanzlei|justiz|verwaltung|jurist/i],
  ["Sport & Events", /sport|event|fitness|fußball|fussball/i],
  ["Gastronomie & Lebensmittel", /gastronom|hotel|restaurant|koch|bäck|baeck|lebensmittel|küche|kueche/i],
  ["Natur & Wissenschaft", /labor|chemie|biolog|natur|wissenschaft|physik|forschung/i]
];
const norm = s => String(s || "").toLowerCase().replace(/ä/g,"ae").replace(/ö/g,"oe").replace(/ü/g,"ue").replace(/ß/g,"ss");
function category(j) {
  const text = [j.title, j.company].join(" ");
  return groups.find(([, re]) => re.test(text))?.[0] || "Sonstiges / nicht zugeordnet";
}
let data = {jobs: []};
function options(el, values) {
  for (const v of [...new Set(values)].sort((a,b)=>a.localeCompare(b,"de"))) {
    const opt = document.createElement("option"); opt.value=v; opt.textContent=v; el.append(opt);
  }
}
function render() {
  const q = norm(search.value.trim());
  const list = data.jobs.filter(j =>
    norm([j.title,j.company,j.city,category(j)].join(" ")).includes(q) &&
    (!area.value || category(j) === area.value) && (!city.value || j.city === city.value));
  $("jobs").replaceChildren();
  for (const j of list) {
    const card = document.createElement("article"); card.className="job";
    const tag = document.createElement("span"); tag.className="tag"; tag.textContent=category(j);
    const h = document.createElement("h2"); h.textContent=j.title;
    const desc = document.createElement("p"); desc.textContent=[j.company,j.city].filter(Boolean).join(" · ");
    const a = document.createElement("a");
    // Use the official BA search rather than the obsolete legacy URL.
    a.href="https://www.arbeitsagentur.de/jobsuche/suche?was="+encodeURIComponent(j.id || "");
    a.textContent="Bei der BA suchen ↗"; a.target="_blank"; a.rel="noopener noreferrer";
    const ref = document.createElement("p"); ref.className="ref"; ref.textContent="Referenz: "+(j.id || "nicht angegeben");
    card.append(tag,h,desc,ref,a); $("jobs").append(card);
  }
  $("status").textContent=list.length+" Treffer · Datenstand: "+(data.updated ? new Date(data.updated).toLocaleString("de-DE") : "unbekannt");
  if (!list.length) { const p=document.createElement("p"); p.textContent="Keine Treffer. Versuche andere Filter."; $("jobs").append(p); }
}
search.addEventListener("input",render); area.addEventListener("change",render); city.addEventListener("change",render);
$("reset").addEventListener("click",()=>{search.value=""; area.value=""; city.value=""; render();});
fetch("internships.json",{cache:"no-store"}).then(r=>{if(!r.ok) throw Error(); return r.json();})
.then(d=>{data={...d,jobs:Array.isArray(d.jobs)?d.jobs:[]}; options(area,data.jobs.map(category)); options(city,data.jobs.map(j=>j.city).filter(Boolean)); render();})
.catch(()=>{$("status").textContent="Daten konnten nicht geladen werden. Bitte später erneut versuchen.";});
