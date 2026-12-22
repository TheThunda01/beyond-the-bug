/* Progressive enhancements. All reading and chapter links are ordinary anchors. */
(() => {
  "use strict";
  const get = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const drawers = all(".mobile-nav details, .site-menu");
  function dismissMenus(except) {
    for (const el of drawers) if (el !== except) el.open = false;
  }

  // Native disclosures also work with scripting disabled.
  drawers.forEach(el => el.addEventListener("toggle", () => {
    if (!el.open) return;
    dismissMenus(el);
    const current = el.querySelector("[aria-current]");
    const list = el.querySelector(".drawer");
    if (current && list && current.offsetTop > list.clientHeight - 60) {
      list.scrollTop = current.offsetTop - list.clientHeight / 2;
    }
  }));
  document.addEventListener("click", event => {
    if (!event.target.closest(".mobile-nav, .site-menu") || event.target.closest("a")) dismissMenus();
  });
  document.addEventListener("focusin", event => {
    if (!event.target.closest(".mobile-nav, .site-menu")) dismissMenus();
  });
  window.addEventListener("resize", () => {
    for (const el of drawers) if (!el.offsetWidth) el.open = false;
  });
  // Track the visible homepage section in both versions of the main navigation.
  const sections = all(".library main > section[id]");
  if (sections.length) {
    const links = all('.masthead a[href^="#"]');
    let last, pending = false;
    function updateSection() {
      pending = false;
      const top = get(".masthead").offsetHeight + 32;
      const atEnd = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2;
      const active = atEnd ? sections[sections.length - 1] :
        sections.filter(el => el.getBoundingClientRect().top <= top).pop();
      if (active === last) return;
      last = active;
      for (const link of links) {
        if (active && link.hash === "#" + active.id) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      }
    }
    function schedule() {
      if (!pending) requestAnimationFrame(updateSection);
      pending = true;
    }
    window.addEventListener("scroll", schedule, {passive: true});
    window.addEventListener("resize", schedule);
    window.addEventListener("load", schedule);
    updateSection();
  }
  const rail = get(".rail");
  if (rail) {
    const current = rail.querySelector('[aria-current="page"]');
    function positionContents() {
      if (!current || !rail.offsetWidth) return;
      const bounds = current.getBoundingClientRect();
      const offset = bounds.top - rail.getBoundingClientRect().top;
      if (offset + bounds.height > rail.clientHeight || offset < 0) {
        rail.scrollTop += offset - rail.clientHeight / 2;
      }
    }
    positionContents();
    document.fonts.ready.then(positionContents);
  }

  // Read progress is page-local. No history, device identifier or storage is needed.
  const progress = get(".progress");
  if (progress) {
    const root = document.documentElement;
    const links = all('#TOC nav a, .drawer nav[aria-label="On this page"] a');
    const targets = [...new Set(links.map(a => document.getElementById(decodeURIComponent(a.hash.slice(1)))))];
    let active, scheduled;
    function frame() {
      scheduled = false;
      const limit = root.scrollHeight - root.clientHeight;
      const ratio = Math.min(1, Math.max(0, window.scrollY / Math.max(1, limit)));
      progress.style.transform = "scaleX(" + ratio + ")";
      if (!targets.length) return;
      const line = get(".masthead").offsetHeight + (get(".mobile-nav")?.offsetHeight || 0) + 36;
      let here = targets[0];
      for (const target of targets) if (target && target.getBoundingClientRect().top <= line) here = target;
      if (limit > 0 && ratio > .999) here = targets[targets.length - 1];
      if (active === here) return;
      active = here;
      for (const a of links) {
        if (decodeURIComponent(a.hash.slice(1)) === active?.id) a.setAttribute("aria-current", "location");
        else a.removeAttribute("aria-current");
      }
    }
    function update() {
      if (!scheduled) requestAnimationFrame(frame);
      scheduled = true;
    }
    window.addEventListener("scroll", update, {passive: true});
    window.addEventListener("resize", update);
    window.addEventListener("load", update);
    if (window.ResizeObserver) new ResizeObserver(update).observe(document.body);
    frame();
  }

  const search = get("#search-dialog");
  if (!search?.showModal) return;
  for (const dialog of all("dialog")) {
    dialog.querySelector(".dismiss").addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", event => {
      if (event.target !== dialog) return;
      const rect = dialog.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right ||
          event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
    });
  }

  // A keyboard shortcut can open a dialog after an anchor changes but before
  // its queued hashchange event. Only close a dialog from the previous location.
  let openedAt;
  function showDialog(dialog) {
    openedAt = location.href;
    dialog.showModal();
  }
  window.addEventListener("hashchange", () => {
    dismissMenus();
    if (openedAt !== location.href) {
      for (const dialog of all("dialog[open]")) dialog.close();
    }
  });
  const zoom = get("#zoom-dialog");
  const viewer = get(".full-figure");
  const enlarge = get("#enlarge");
  function magnify(on) {
    viewer.classList.toggle("enlarged", on);
    enlarge.textContent = on ? "Fit to screen" : "Zoom in";
    viewer.scrollTop = viewer.scrollLeft = 0;
  }
  enlarge.addEventListener("click", () => magnify(!viewer.classList.contains("enlarged")));
  for (const link of all("a.lightbox")) {
    link.setAttribute("aria-haspopup", "dialog");
    link.addEventListener("click", event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button) return;
      event.preventDefault();
      const image = link.querySelector("img").cloneNode();
      image.removeAttribute("style");
      viewer.replaceChildren(image);
      const caption = link.closest(".book-exhibit")?.querySelector("strong");
      get("#zoom-title").textContent = caption?.textContent || "Study figure";
      magnify(false);
      showDialog(zoom);
    });
  }

  const trigger = get(".search-trigger");
  const input = get("#query");
  const status = get("#search-status");
  const results = get("#results");
  const source = new URL(document.body.dataset.index, document.baseURI);
  const base = new URL("../", source);
  let index = null, loading = false;
  const normalize = value => value.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
  function prepare([collection, title, heading, address, body]) {
    const name = title + (heading ? " · " + heading : "");
    const label = normalize(collection + " " + name);
    return {collection, name, address, body, label, section: normalize(heading), words: normalize(body)};
  }
  function rank(entry, words, query) {
    // Only chapter subsections repeat a parent title. A project or essay has
    // its own title even though its address is a fragment of the homepage.
    const inside = ["APE", "ILE", "Study"].includes(entry.collection) && entry.address.includes("#");
    if (inside && !words.some(word => entry.section.includes(word) || entry.words.includes(word))) return -1;
    let score = inside ? 0 : 4;
    if (entry.section.includes(query)) score += 20;
    if (entry.label.includes(query)) score += 40;
    if (entry.words.includes(query)) score += 10;
    for (const word of words) {
      if (entry.label.includes(word)) score += 8;
      else if (!entry.words.includes(word)) return -1;
      else score += 1;
    }
    return score;
  }
  function snippet(entry, terms) {
    let start = -1;
    for (const word of terms) {
      start = entry.words.indexOf(word);
      if (start >= 0) break;
    }
    start = Math.max(0, start - 48);
    if (start > 0) start = entry.body.lastIndexOf(" ", start) + 1;
    const end = start + 170;
    return (start ? "…" : "") + entry.body.slice(start, end).trim() + (entry.body.length > end ? "…" : "");
  }
  function result(entry, terms) {
    const row = document.createElement("li");
    const link = document.createElement("a");
    link.href = new URL(entry.address, base).href;
    const category = document.createElement("span");
    category.className = "label " + entry.collection.toLowerCase();
    category.textContent = entry.collection;
    const name = document.createElement("strong");
    name.textContent = entry.name;
    const text = document.createElement("span");
    text.textContent = snippet(entry, terms);
    link.append(category, name, text);
    row.append(link);
    return row;
  }

  function showResults() {
    if (!index) return;
    results.replaceChildren();
    const query = normalize(input.value.trim());
    const terms = [...new Set(query.match(/[\p{L}\p{N}]+/gu) || [])];
    if (!terms.length) {
      status.textContent = "Enter a title, name or topic.";
      return;
    }
    const matches = index.map(entry => ({entry, score: rank(entry, terms, query)}))
      .filter(m => m.score >= 0).sort((a, b) => b.score - a.score);
    const count = matches.length;
    status.textContent = count === 0 ? "No matches. Try a different word or a shorter phrase." :
      count + (count === 1 ? " result" : " results");
    results.append(...matches.map(match => result(match.entry, terms)));
    results.scrollTop = 0;
  }
  function openSearch() {
    dismissMenus();
    showDialog(search);
    input.focus();
    input.select();
    if (index) return showResults();
    if (loading) return;
    loading = true;
    status.textContent = "Loading the index…";
    const script = document.createElement("script");
    script.src = source.href;
    script.onload = () => {
      loading = false;
      index = window.bookIndex.map(prepare);
      delete window.bookIndex;
      showResults();
    };
    script.onerror = () => {
      loading = false;
      status.textContent = "Search could not load. Close this window and try again.";
    };
    document.head.append(script);
  }
  trigger.hidden = false;
  trigger.addEventListener("click", openSearch);
  input.addEventListener("input", showResults);
  results.addEventListener("click", event => {
    if (event.target.closest("a")) search.close();
  });
  search.addEventListener("keydown", event => {
    if (event.key === "Escape") {
      event.preventDefault();
      search.close();
      return;
    }
    if (event.key === "Enter" && event.target === input) {
      event.preventDefault();
      results.querySelector("a")?.click();
    }
    if (!["ArrowDown", "ArrowUp"].includes(event.key)) return;
    const choices = [input, ...results.querySelectorAll("a")];
    const position = choices.indexOf(document.activeElement);
    if (position < 0) return;
    event.preventDefault();
    const offset = event.key === "ArrowDown" ? 1 : -1;
    choices[(position + offset + choices.length) % choices.length].focus();
  });
  document.addEventListener("keydown", event => {
    if (event.defaultPrevented || event.altKey || event.isComposing || zoom.open) return;
    if (event.key === "Escape" && !search.open) {
      const open = drawers.find(el => el.open);
      if (open) {
        open.querySelector("summary").focus();
        dismissMenus();
      }
    }
    const shortcut = (event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k";
    const slash = event.key === "/" && !event.metaKey && !event.ctrlKey &&
      !event.target.closest("input,select,textarea,[contenteditable]");
    if (shortcut || slash) {
      event.preventDefault();
      if (search.open) input.select();
      else openSearch();
    }
  });
})();
