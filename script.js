const $ = id => document.getElementById(id);
const search = $("search");
const area = $("area");
const city = $("city");
const source = $("source");
const resetBtn = $("reset");
const jobsEl = $("jobs");
const statusEl = $("status");

const groups = [
  ["Recht & Verwaltung", /recht|anwalt|kanzlei|justiz|jurist|oeffentlicher dienst|rathaus|behoerde/i],
  ["Handwerk & Industrie", /handwerk|industrie|mechanik|werkstatt|schreiner|metall|produktion|kfz|automobil|bau\b|elektroniker/i],
  ["IT & Technik", /informat|\bit\b|software|elektron|technik|mechatron|digital|programm|computer|entwickl/i],
  ["Gesundheit & Soziales", /gesund|pflege|medizin|arzt|aerzt|sozial|erzieh|therap|kranken|apotheke/i],
  ["Medien & Design", /medien|design|grafik|fotograf|journal|gestaltung|film|kommunikation/i],
  ["Sport & Events", /sport|event|fitness|fussball/i],
  ["Gastronomie & Lebensmittel", /gastronom|hotel|restaurant|koch|baeck|lebensmittel|kueche/i],
  ["Natur & Wissenschaft", /labor|chemie|biolog|natur|wissenschaft|physik|forschung/i],
  ["Wirtschaft & Büro", /wirtschaft|buero|kaufm|verwaltung|bank|versicher|steuer|finanz|management|handel|verkauf|retail|marketing|logistik/i]
];

const norm = s =>
  String(s || "")
    .toLowerCase()
    .replace(/ä/g, "ae")
    .replace(/ö/g, "oe")
    .replace(/ü/g, "ue")
    .replace(/ß/g, "ss");

function category(j) {
  const text = norm([j.title, j.company].join(" "));
  return groups.find(([, re]) => re.test(text))?.[0] || "Sonstiges / nicht zugeordnet";
}

function getSource(j) {
  return j.source || "Bundesagentur für Arbeit";
}

let data = { updated: null, jobs: [] };

function fillSelect(el, defaultLabel, values) {
  el.replaceChildren();
  const def = document.createElement("option");
  def.value = "";
  def.textContent = defaultLabel;
  el.append(def);

  for (const v of [...new Set(values)].sort((a, b) => a.localeCompare(b, "de"))) {
    const opt = document.createElement("option");
    opt.value = v;
    opt.textContent = v;
    el.append(opt);
  }
}

function render() {
  const q = norm(search.value.trim());
  const hasFilters = Boolean(q || area.value || city.value || source.value);
  resetBtn.hidden = !hasFilters;

  const list = data.jobs.filter(j => {
    const cat = category(j);
    const src = getSource(j);
    const haystack = norm([j.title, j.company, j.city, j.id, cat, src].join(" "));
    return (
      haystack.includes(q) &&
      (!area.value || cat === area.value) &&
      (!city.value || j.city === city.value) &&
      (!source.value || src === source.value)
    );
  });

  jobsEl.replaceChildren();

  for (const j of list) {
    const card = document.createElement("article");
    card.className = "job";

    const badges = document.createElement("div");
    badges.className = "badges";

    const tag = document.createElement("span");
    tag.className = "tag";
    tag.textContent = category(j);

    const srcName = getSource(j);
    const srcTag = document.createElement("span");
    srcTag.className = "tag tag--source";
    srcTag.textContent = srcName;

    badges.append(tag, srcTag);

    const h = document.createElement("h2");
    h.textContent = j.title || "Ohne Titel";

    const meta = document.createElement("p");
    meta.className = "meta";
    meta.textContent = [j.company, j.city].filter(Boolean).join(" · ") || "Keine Angabe";

    const footer = document.createElement("div");
    footer.className = "card-footer";

    const ref = document.createElement("p");
    ref.className = "ref";
    ref.textContent = j.id ? `Ref: ${j.id}` : "Ref: k. A.";

    const isBa = srcName === "Bundesagentur für Arbeit";
    const baUrl = `https://www.arbeitsagentur.de/jobsuche/suche?was=${encodeURIComponent(j.id || "")}`;
    const hasDeadDomain = typeof j.url === "string" && j.url.includes("jobsuche.arbeitsagentur.de");

    const a = document.createElement("a");
    a.className = "cta";
    a.href = isBa || !j.url || hasDeadDomain ? baUrl : j.url;
    a.textContent = "Zum Angebot ↗";
    a.target = "_blank";
    a.rel = "noopener noreferrer";

    footer.append(ref, a);
    card.append(badges, h, meta, footer);
    jobsEl.append(card);
  }

  const updatedText = data.updated
    ? new Date(data.updated).toLocaleString("de-DE", { dateStyle: "medium", timeStyle: "short" })
    : "noch keine Daten";

  statusEl.textContent = `${list.length} Treffer · Datenstand: ${updatedText}`;

  if (!list.length) {
    const empty = document.createElement("div");
    empty.className = "empty";
    const strong = document.createElement("strong");
    strong.textContent = data.jobs.length ? "Keine passenden Treffer gefunden" : "Aktuell sind keine Angebote geladen";
    const p
