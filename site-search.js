(() => {
  "use strict";
  const normalize = value => String(value).toLocaleLowerCase("tr-TR").normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "").replace(/ı/g, "i")
    .replace(/[^a-z0-9]+/g, " ").trim();
  const aliases = {
    "gubreleme.html": "taban gubresi dap tsp potasyum fosfor azot yaprak analizi",
    "visne-gubreleme-takvimi.html": "taban gubresi subat mart aylik besleme",
    "tefenni-visne-besleme-protokolu.html": "taban gubresi toprak analizi besin",
    "hastaliklar.html": "zararli ilaclama yaprak hastaligi",
    "akilli-bahce.html": "sensor don riski sicaklik",
    "bahcem.html": "bahce defteri kayit verim",
    "visne-cesitleri.html": "cesit cesitleri anac katalog karsilastirma",
    "araclar.html": "hesaplama hesaplayici araclar maliyet",
    "visne-ekonomisi.html": "maliyet kar kazanc gelir",
    "visne-alicilari.html": "satis pazar alici",
    "haftalik-visne-bakim-programi.html": "hafta 2027 plan takvim",
    "takvim.html": "aylik plan takvim",
    "guncel.html": "hava durumu don uyari guncel",
    "videolar.html": "video shorts youtube visne bahcesi tv kis bakimi 3 kontrol"
  };
  const wordMatch = (words, term) => words.some(word => word === term || (term.length >= 4 && word.startsWith(term)));
  function findPages(index, query) {
    const cleaned = normalize(query);
    const terms = [...new Set(cleaned.split(" ").filter(Boolean))].slice(0, 12);
    if (!terms.length) return [];
    return index.map(([path, title, description]) => {
      const normalizedTitle = normalize(title);
      const titleWords = normalizedTitle.split(" ");
      const descriptionWords = normalize(description).split(" ");
      const keywords = normalize(path.replace(/\.html$/, "") + " " + (aliases[path] || "")).split(" ");
      let score = 0;
      for (const term of terms) {
        const a = wordMatch(titleWords, term);
        const b = wordMatch(keywords, term);
        const c = wordMatch(descriptionWords, term);
        if (!(a || b || c)) return null;
        score += (a ? 8 : 0) + (b ? 4 : 0) + (c ? 2 : 0);
      }
      if (normalizedTitle.includes(cleaned)) score += 12;
      if (path.startsWith("visne-profil-") && !terms.some(t => wordMatch(titleWords, t) && !["visne", "cesit", "cesidi", "profil"].includes(t))) score -= 3;
      return {path, title, description, score};
    }).filter(Boolean).sort((a,b) => b.score-a.score || a.title.localeCompare(b.title, "tr"));
  }

  if (typeof module !== "undefined" && module.exports) module.exports = { normalize, findPages };
  if (typeof document === "undefined") return;
  const index = window.VISNE_SEARCH_INDEX;
  if (!Array.isArray(index) || !index.length) return;
  for (const section of document.querySelectorAll("[data-site-search]")) {
    const form = section.querySelector("form");
    const input = section.querySelector("input");
    const status = section.querySelector("[data-search-status]");
    const results = section.querySelector("[data-search-results]");
    const more = section.querySelector("[data-search-more]");
    const controls = section.querySelector("[data-search-controls]");
    const fallback = section.querySelector("[data-search-fallback]");
    let matches = [], limit = 8;
    function render() {
      results.replaceChildren();
      for (const match of matches.slice(0, limit)) {
        // All hrefs are validated local HTML paths; metadata is rendered as text.
        if (!/^[a-z0-9-]+\.html$/.test(match.path)) continue;
        const item = document.createElement("li");
        const link = document.createElement("a");
        link.href = match.path === "index.html" ? "/" : match.path;
        link.textContent = match.title;
        const desc = document.createElement("p");
        desc.textContent = match.description;
        item.append(link, desc);
        results.append(item);
      }
      const count = matches.length;
      const shown = results.childElementCount;
      status.textContent = count ? count + " sonuç · " + shown + " gösteriliyor" : "Sonuç bulunamadı. Daha kısa veya farklı bir kelime deneyin.";
      results.hidden = !shown;
      more.hidden = shown >= count;
    }
    function search() {
      limit = 8;
      if (!normalize(input.value)) {
        matches = [];
        results.replaceChildren();
        results.hidden = true;
        more.hidden = true;
        status.textContent = index.length + " sayfada arama yapın.";
        return;
      }
      matches = findPages(index, input.value);
      render();
    }
    form.addEventListener("submit", event => { event.preventDefault(); search(); });
    input.addEventListener("input", search);
    section.querySelector("[data-search-clear]").addEventListener("click", () => {
      input.value = ""; search(); input.focus();
    });
    for (const button of section.querySelectorAll("[data-search-query]")) {
      button.addEventListener("click", () => { input.value = button.dataset.searchQuery; search(); });
    }
    more.addEventListener("click", () => {
      const previousCount = results.childElementCount;
      limit += 8;
      render();
      results.children[previousCount]?.querySelector("a")?.focus();
    });
    controls.hidden = false;
    fallback.hidden = true;
    search();
  }
})();
