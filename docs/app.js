(() => {
'use strict';

const $ = selector => document.querySelector(selector);
const root = document.documentElement;
const themeButton = $('#theme');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');

function setTheme(name) {
  root.dataset.theme = name;
  $('[name=color-scheme]').content = name;
  $('[name=theme-color]').content = name === 'light' ? '#F5F7F9' : '#050507';
  themeButton.ariaLabel = themeButton.title = name === 'light' ? 'Use dark theme' : 'Use light theme';

}
let desiredTheme = root.dataset.theme;
let changingTheme = false;

async function renderTheme() {
  if (changingTheme) return;
  changingTheme = true;
  try {
    // Keep a single reveal in flight. Rapid input only changes the destination.
    while (desiredTheme !== root.dataset.theme) {
      const next = desiredTheme;
      if (reduced.matches || !document.startViewTransition || document.hidden) {
        setTheme(next);
        break;
      }
      const rect = themeButton.getBoundingClientRect();
      const x = rect.left + rect.width / 2, y = rect.top + rect.height / 2;
      const radius = Math.ceil(Math.hypot(Math.max(x, innerWidth-x), Math.max(y, innerHeight-y)));
      const transition = document.startViewTransition(() => setTheme(next));
      try {
        await transition.ready;
        root.animate({clipPath: [0,radius].map(r => 'circle(' + r + 'px at ' + x + 'px ' + y + 'px)')},
          {duration: 440, easing: 'ease-out', pseudoElement: '::view-transition-new(root)'});
      } catch { /* A hidden page can skip the reveal. */ }
      await transition.finished;
    }
  } catch {
    setTheme(desiredTheme);
  } finally {
    changingTheme = false;
  }
}
themeButton.addEventListener('click', () => {
  desiredTheme = desiredTheme === 'dark' ? 'light' : 'dark';
  try {
    localStorage.setItem('rfs-theme', desiredTheme);
    localStorage.setItem('color-scheme', desiredTheme);
  } catch {}
  renderTheme();
});
window.addEventListener('storage', e => {
  if (['rfs-theme','color-scheme'].includes(e.key) && ['light','dark'].includes(e.newValue)) {
    desiredTheme = e.newValue;
    if (!changingTheme) setTheme(desiredTheme);
  }
});
setTheme(desiredTheme);

const triggerDownload = (filename, content, type = "text/plain;charset=utf-8") => {
  const blob = new Blob([content.endsWith("\n") ? content : `${content}\n`], {
    type,
  });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.style.display = "none";
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
};

// XSS-safe inline formatting for `code` and **bold** inside installSteps
const appendRichText = (parent, text) => {
  const str = String(text || "");
  const rx = /(`[^`]+`|\*\*[^*]+\*\*)/g;
  let last = 0;
  let m;
  while ((m = rx.exec(str)) !== null) {
    if (m.index > last) {
      parent.append(document.createTextNode(str.slice(last, m.index)));
    }
    const token = m[0];
    if (token.startsWith("`")) {
      const code = document.createElement("code");
      code.textContent = token.slice(1, -1);
      parent.append(code);
    } else {
      const strong = document.createElement("strong");
      strong.textContent = token.slice(2, -2);
      parent.append(strong);
    }
    last = m.index + token.length;
  }
  if (last < str.length) {
    parent.append(document.createTextNode(str.slice(last)));
  }
};

// XSS-safe lightweight syntax highlighter (pure textNode + span creation)
const appendHighlightedLine = (parent, line, lang) => {
  const trimmed = line.trimStart();
  if (
    trimmed.startsWith("#") ||
    trimmed.startsWith(";") ||
    trimmed.startsWith("//") ||
    trimmed.startsWith("--") ||
    trimmed.startsWith("/*") ||
    trimmed.startsWith("<!--")
  ) {
    const span = document.createElement("span");
    span.className = "rfs-tok-com";
    span.textContent = line;
    parent.append(span);
    return;
  }

  if (lang === "pn1" && line.startsWith("pn1:")) {
    const parts = line.split(":");
    if (parts.length >= 4) {
      const add = (cls, txt) => {
        const s = document.createElement("span");
        if (cls) s.className = cls;
        s.textContent = txt;
        parent.append(s);
      };
      add("rfs-tok-kw", parts[0]);
      parent.append(document.createTextNode(":"));
      add("rfs-tok-fn", parts[1]);
      parent.append(document.createTextNode(":"));
      add("rfs-tok-str", parts[2]);
      parent.append(document.createTextNode(":"));
      const rest = parts.slice(3).join(":");
      const byIdx = rest.lastIndexOf(",by=");
      if (byIdx !== -1) {
        add("rfs-tok-num", rest.slice(0, byIdx));
        parent.append(document.createTextNode(","));
        add("rfs-tok-com", rest.slice(byIdx + 1));
      } else {
        add("rfs-tok-num", rest);
      }
      return;
    }
  }

  if ((lang === "toml" || lang === "ini") && /^\[[^\]]+\]\s*$/.test(trimmed)) {
    const span = document.createElement("span");
    span.className = "rfs-tok-fn";
    span.textContent = line;
    parent.append(span);
    return;
  }

  // Tokenize quoted strings, hex colors, keys before : or =
  const tokenRx = /("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|#[0-9A-Fa-f]{6,8}\b)/g;
  let last = 0;
  let m;
  while ((m = tokenRx.exec(line)) !== null) {
    if (m.index > last) {
      const chunk = line.slice(last, m.index);
      if (last === 0 && /^[\s]*[A-Za-z0-9_.\-@]+\s*[=:]/.test(chunk)) {
        const eqMatch = chunk.match(/^(\s*)([A-Za-z0-9_.\-@]+)(\s*[=:])(.*)$/);
        if (eqMatch) {
          if (eqMatch[1]) parent.append(document.createTextNode(eqMatch[1]));
          const k = document.createElement("span");
          k.className = "rfs-tok-fn";
          k.textContent = eqMatch[2];
          parent.append(k);
          parent.append(document.createTextNode(eqMatch[3] + eqMatch[4]));
        } else {
          parent.append(document.createTextNode(chunk));
        }
      } else {
        parent.append(document.createTextNode(chunk));
      }
    }
    const tok = m[0];
    const sp = document.createElement("span");
    if (tok.startsWith("#")) {
      sp.className = "rfs-tok-num";
    } else if (lang === "json" && line.slice(m.index + tok.length).trimStart().startsWith(":")) {
      sp.className = "rfs-tok-fn";
    } else {
      sp.className = "rfs-tok-str";
    }
    sp.textContent = tok;
    parent.append(sp);
    last = m.index + tok.length;
  }
  if (last < line.length) {
    parent.append(document.createTextNode(line.slice(last)));
  }
};

const renderHighlightedCode = (codeEl, snippet, lang) => {
  codeEl.replaceChildren();
  const lines = String(snippet || "").split("\n");
  lines.forEach((line, idx) => {
    appendHighlightedLine(codeEl, line, lang);
    if (idx < lines.length - 1) {
      codeEl.append(document.createTextNode("\n"));
    }
  });
};

const repoUrl = (base, relPath) =>
  encodeURI(`${base}${String(relPath || "").replace(/^\/+/, "")}`);

const deriveDownloadFilename = (app, variant) => {
  const extByLang = {
    json: "json",
    toml: "toml",
    lua: "lua",
    css: "css",
    sh: "sh",
    ps1: "ps1",
    ini: "gitconfig",
    conf: "conf",
    xml: "xaml",
    pn1: "txt",
    yaml: "yaml",
    kdl: "kdl",
    vim: "vim",
    el: "el",
    properties: "theme",
  };
  const allowedExtsByLang = {
    json: [".json", ".sublime-color-scheme"],
    toml: [".toml"],
    lua: [".lua"],
    css: [".css", ".rasi"],
    sh: [".sh"],
    ps1: [".ps1"],
    ini: [".gitconfig", ".ini", ".theme", ".cfg", ".colorscheme", ".reg"],
    conf: [".conf", ".minttyrc", ".tmux", ".theme"],
    xml: [".xaml", ".xml", ".ps1xml", ".itermcolors"],
    pn1: [".txt"],
    yaml: [".yaml", ".yml"],
    kdl: [".kdl"],
    vim: [".vim"],
    el: [".el"],
    properties: [".theme", ".properties"],
  };
  const lang = variant.copyLang || "text";
  const ext = extByLang[lang] || "txt";
  const filePath = variant.file || "";
  const base = filePath.split("/").pop() || "";
  const lowerBase = base.toLowerCase();

  if (app.slug === "privacynotes") {
    return `privacynotes-${variant.id}.txt`;
  }
  if (!base || lowerBase === "manifest.json" || lowerBase === "stylesheet.qss" || lowerBase === "theme.toml" || lowerBase === "theme.yml" || lowerBase === "colors.yaml") {
    return `${app.slug}-${variant.id}.${ext}`;
  }
  if ((app.slug === "ghostty" || app.slug === "wireshark") && lang === "conf" && !base.includes(".")) {
    return `${app.slug}-${variant.id === lowerBase ? lowerBase : `${variant.id}-${lowerBase}`}`;
  }
  const allowed = allowedExtsByLang[lang] || [];
  const extMatches = allowed.some((suffix) => lowerBase.endsWith(suffix));
  if (extMatches) {
    return `${app.slug}-${lowerBase.replace(/\s+/g, "-")}`;
  }
  return `${app.slug}-${variant.id}.${ext}`;
};


const repo = 'https://github.com/Real-Fruit-Snacks/rfs-themes/';
const dialog = $('#detail');
const list = $('#apps-grid');
const search = $('#app-search');
const category = $('#category');
// The unfiltered collection fills seven equal pages. Keep the controls
// above the results so even a one-card search leaves them in place.
const limit = 8;
const reserve = window.RFS.reserveLabel;
const packLabel = reserve($('#pack span'), 'Preparing ZIP…');
const pageNumber = reserve($('#page-number'), 'Page 8 of 8', 'No pages');
const countLabel = reserve($('#result-count'), 'Showing 88–88 of 88 apps', 'Theme list unavailable.');
let appTitle, categoryTitle, paletteTitle, iconSelection, packageSize;
let categoryNames, appNames;
let catalog, selected, variant, page = 0, visible = [];
let activeDownload;
let theme = 'cyclorama-dawn', lastCard, feedbackTimer, loadAttempt = 0;

function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}

function labelVariant(container, value) {
  container.querySelectorAll('[data-variant]').forEach(button => {
    button.setAttribute('aria-pressed', String(button.dataset.variant === value));
  });
}

function selectPage(index, move = false) {
  const query = search.value.trim().toLowerCase();
  visible = catalog.apps.filter(a => (!category.value || a.category === category.value)
    && [a.name, a.slug, a.format, a.category, ...a.variants.map(v => v.file),
      ...(a.variants[0].sidebar?.icons.map(icon => icon.label) || [])]
      .some(value => value.toLowerCase().includes(query)));
  const pages = Math.ceil(visible.length / limit);
  page = Math.max(0, Math.min(pages - 1, index));
  const start = page * limit;
  countLabel.textContent = visible.length
    ? 'Showing ' + (start + 1) + '–' + Math.min(start + limit, visible.length) + ' of ' + visible.length
      + (visible.length === 1 ? ' app' : ' apps')
    : 'No apps match.';
  $('#no-results').hidden = !!visible.length;
  $('#reset').disabled = !query && !category.value;
  pageNumber.textContent = pages ? 'Page ' + (page + 1) + ' of ' + pages : 'No pages';
  $('#previous').disabled = !page;
  $('#next').disabled = page + 1 >= pages;
  $('#pager').setAttribute('aria-label', 'Gallery pages · ' + pageNumber.textContent);

  const items = visible.slice(start, start + limit).map(a => {
    const v = a.variants.find(t => t.id === theme);
    const li = el('li');
    const link = el('a', null, 'app-card');
    link.href = '#app=' + a.slug + '&variant=' + theme;
    link.dataset.slug = a.slug;
    link.setAttribute('aria-label', 'Preview ' + a.name + ' in ' + v.name);
    link.addEventListener('click', e => {
      if (e.ctrlKey || e.shiftKey || e.metaKey || e.altKey) return;
      e.preventDefault();
      openApp(a, theme, link);
    });
    const image = new Image(660, 390);
    image.alt = '';
    image.loading = 'lazy';
    image.src = v.preview;
    const row = el('div', null, 'caption');
    const title = el('div');
    const name = el('h3', a.name);
    const group = el('span', a.category, 'app-category');
    reserve(name, ...appNames);
    reserve(group, ...categoryNames);
    title.append(name, group);
    row.append(title, $('#inspector svg').cloneNode(true));
    link.append(image, row);
    li.append(link);
    return li;
  });
  list.replaceChildren(...items);
  if (!loadingBar.hidden && !loadingBar.isConnected) document.body.append(loadingBar);
  if (move) {
    const first = list.querySelector('a');
    first?.focus({preventScroll:true});
    first?.scrollIntoView({block:'center'});
    first?.querySelector('.caption').scrollIntoView({block:'nearest'});
  }
}

function route(a, id) {
  return '#app=' + a.slug + '&variant=' + id;
}
function openApp(a, id, trigger) {
  lastCard = trigger;
  // A preview that failed or is still loading gives up its place in the history.
  if (linkedApp().app) history.replaceState(history.state, '', route(a, id));
  else history.pushState({gallery:true}, '', route(a, id));
  inspect(a, id);
}

let iconId;
const designList = $('#icon-options');
const themeSamples = $('#icon-variants');

function iconChoice(name, size) {
  const button = el('button');
  button.type = 'button';
  button.setAttribute('aria-label', name);
  const image = new Image(size, size);
  image.alt = '';
  button.append(image, el('span', name));
  return button;
}

function mountIcons(app, requested) {
  const sidebar = app.variants[0].sidebar;
  $('#sidebar-icons').hidden = $('#sidebar-actions').hidden = !sidebar;
  $('#extract').hidden = !!sidebar;
  iconId = sidebar?.icons.find(icon => icon.id === requested)?.id;
  if (!sidebar || designList.childElementCount) return;

  iconSelection = reserve($('#icon-selection'), ...sidebar.icons.flatMap(icon =>
    app.variants.map(v => icon.label + ' · ' + v.name)));
  for (const icon of sidebar.icons) {
    const button = iconChoice(icon.label, 64);
    button.setAttribute('role', 'radio');
    button.dataset.icon = icon.id;
    button.title = icon.label;
    button.addEventListener('click', () => {
      iconId = icon.id;
      renderIcons();
      updateRoute();
    });
    designList.append(button);
  }
  for (const v of app.variants) {
    const button = iconChoice(v.name.replace(/^Cyclorama /, ''), 40);
    button.setAttribute('aria-label', v.name);
    button.style.backgroundColor = v.sidebar.background;
    button.style.color = v.sidebar.text;
    button.addEventListener('click', () => {
      iconId = currentIcon(variant).id;
      renderSample(v.id);
    });
    themeSamples.append(button);
  }
}

function currentIcon(v) {
  return v.sidebar.icons.find(icon => icon.id === iconId) || v.sidebar.icons[0];
}

function setDrawing(button, icon) {
  const url = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(icon.svg);
  const img = button.querySelector('img');
  if (img.getAttribute('src') !== url) img.src = url;
}

function renderIcons() {
  if (!variant.sidebar) return;
  const active = currentIcon(variant);
  variant.sidebar.icons.forEach((icon, i) => {
    const button = designList.children[i];
    const checked = icon === active;
    button.setAttribute('aria-checked', String(checked));
    button.tabIndex = checked ? 0 : -1;
    setDrawing(button, icon);
  });
  selected.variants.forEach((v, i) => {
    const button = themeSamples.children[i];
    button.setAttribute('aria-pressed', String(v === variant));
    setDrawing(button, currentIcon(v));
  });
  iconSelection.textContent = active.label + ' · ' + variant.name;
  $('#feedback').hidden = true;
}

function showIcons() {
  designList.querySelector('[aria-checked=true]').focus({preventScroll:true});
  $('#sidebar-icons').scrollIntoView({block:'start'});
}

designList.addEventListener('keydown', e => {
  if (e.altKey || e.ctrlKey || e.metaKey) return;
  const buttons = [...designList.children];
  const i = buttons.indexOf(e.target);
  if (i < 0) return;
  const columns = getComputedStyle(designList).gridTemplateColumns.split(' ').length;
  const next = {ArrowRight:i+1, ArrowLeft:i-1, ArrowUp:i-columns, ArrowDown:i+columns,
    Home:0, End:buttons.length-1}[e.key];
  if (next === undefined) return;
  e.preventDefault();
  const target = buttons[(next + buttons.length) % buttons.length];
  target.click();
  target.focus();
});
$('#go-icons').addEventListener('click', () => {
  iconId = currentIcon(variant).id;
  updateRoute();
  showIcons();
});
$('#icon-save').addEventListener('click', () => {
  const active = currentIcon(variant);
  const file = selected.slug + '-' + active.id + '-' + variant.id + '.svg';
  triggerDownload(file, active.svg, 'image/svg+xml;charset=utf-8');
  note('Download started for ' + active.label + ' · ' + variant.name + '.', 'ok');
});

function updateRoute() {
  const target = route(selected, variant.id) + (iconId ? '&icon=' + encodeURIComponent(iconId) : '');
  if (location.hash !== target) history.replaceState(history.state, '', target);
}

function renderPreview() {
  const views = $('#windows-views');
  views.hidden = selected.slug !== 'windows';
  $('#color-name').hidden = !views.hidden;
  const wallpaper = !views.hidden && views.querySelector('[data-view=wallpaper]').getAttribute('aria-pressed') === 'true';
  const path = wallpaper ? 'assets/previews/windows/' + variant.id + '-wallpaper.png' : variant.preview;
  $('#preview').src = $('#full-size').href = path;
  $('#preview').alt = wallpaper ? variant.name + ' desktop wallpaper without windows.'
    : selected.name + ' in ' + variant.name + ' with the theme colors below.';
}
$('#windows-views').addEventListener('click', e => {
  const chosen = e.target.closest('button');
  if (!chosen) return;
  for (const button of e.currentTarget.querySelectorAll('button')) {
    button.setAttribute('aria-pressed', String(button === chosen));
  }
  renderPreview();
});

function renderSample(id) {
  variant = selected.variants.find(v => v.id === id) || selected.variants[0];
  labelVariant($('#detail-theme'), variant.id);
  renderPreview();
  paletteTitle.textContent = variant.name + ' · ' + (variant.mode === 'light' ? 'Light' : 'Dark');
  $('#code-label').textContent = variant.copyLabel || 'Settings snippet';
  reserve($('#code-label'), ...selected.variants.map(v => v.copyLabel || 'Settings snippet'));
  $('#language').textContent = variant.copyLang.toUpperCase();
  renderHighlightedCode($('#code'), variant.copySnippet, variant.copyLang);
  $('#swatches').replaceChildren(...variant.swatches.map(({hex, label}) => {
    const button = el('button');
    button.type = 'button';
    button.title = 'Copy ' + label + ' ' + hex;
    button.setAttribute('aria-label', button.title);
    const swatch = el('i');
    swatch.style.backgroundColor = hex;
    const name = el('span', label, 'color-label');
    reserve(name, 'Background', 'Secondary');
    button.append(swatch, name, el('code', hex));
    button.addEventListener('click', () => copy(hex, hex + ' copied.'));
    return button;
  }));
  $('#feedback').hidden = true;
  renderIcons();
  updateRoute();
}

function sizeLabel(download) {
  const size = download.bytes < 1048576
    ? Math.ceil(download.bytes / 1024) + ' KB' : (download.bytes / 1048576).toFixed(1) + ' MB';
  return 'All three themes · ' + size;
}

// Install steps, snippets and swatches load for the first preview. The cards only need the index.
let details, opening = 0;
function loadDetails() {
  return details ??= fetch('assets/catalog.json?v=1.3.3').then(async response => {
    if (!response.ok) throw Error(response.status);
    const {apps} = await response.json();
    for (const app of catalog.apps) {
      const {variants, ...info} = apps.find(a => a.slug === app.slug);
      app.variants.forEach((v, i) => Object.assign(v, variants[i]));
      Object.assign(app, info);
    }
  }).catch(error => { details = null; throw error; });
}

// Show that a preview is on its way, on the card that was chosen. Fast connections never see it.
// Keep hold of the bar. New cards replace the old ones, and a bar inside one leaves the page with it.
const loadingBar = $('#loading');
let loadingTimer;
function showLoading(on) {
  clearTimeout(loadingTimer);
  loadingBar.hidden = true;
  $('#loading-status').textContent = '';
  if (on) loadingTimer = setTimeout(() => {
    (lastCard?.isConnected ? lastCard : document.body).append(loadingBar);
    loadingBar.hidden = false;
    $('#loading-status').textContent = 'Loading preview…';
  }, 200);
}

async function inspect(a, id, requestedIcon) {
  const request = ++opening;
  if (!a.installSteps) {
    showLoading(true);
    try {
      await loadDetails();
    } catch {
      if (request !== opening) return;
      showLoading(false);
      $('#listing-error').hidden = false;
      $('#reload').focus();
      return;
    }
    // A newer choice or the Back button replaces this one.
    if (request !== opening) return;
  }
  showLoading(false);
  $('#listing-error').hidden = true;
  cancelDownload();
  selected = a;
  mountIcons(a, requestedIcon);
  appTitle.textContent = a.name;
  categoryTitle.textContent = a.category;
  $('#app-select').value = a.slug;
  $('#pack').setAttribute('aria-label', 'Download ZIP for ' + a.name);
  $('#format').textContent = a.format;
  $('#pack').href = a.download.path;
  $('#pack').download = a.download.path.split('/').pop();
  packageSize.textContent = sizeLabel(a.download);
  $('#steps').replaceChildren(...a.installSteps.map(text => {
    const li = el('li');
    appendRichText(li, text);
    return li;
  }));
  $('#source').href = repoUrl(repo + 'tree/main/', a.path);
  const files = a.files.map(f => {
    const li = el('li'), link = el('a', f.label);
    const folder = f.path.startsWith('apps/privacynotes/icons/');
    link.href = repoUrl(repo + (folder ? 'tree' : 'blob') + '/main/', f.path);
    li.append(link);
    return li;
  });
  const homepage = el('a', a.name + ' website');
  homepage.href = a.homepage;
  const site = el('li');
  site.append(homepage);
  $('#files').replaceChildren(...files, site);
  dialog.querySelectorAll('details').forEach(d => d.open = false);
  $('#snippet').open = a.slug === 'privacynotes';
  renderSample(id);
  if (!dialog.open) dialog.showModal();
  $('.dialog-scroll').scrollTop = 0;
  if (iconId) showIcons();
}

function linkedApp() {
  const raw = location.hash.slice(1);
  const params = new URLSearchParams(raw);
  const slug = raw === 'inspector' ? 'vscode' : params.get('app') || raw;
  return {app: catalog.apps.find(t => t.slug === slug), params};
}

// Going back takes the browser a moment. A second Close in that time would leave the gallery.
let goingBack = null;
function wentBack() {
  clearTimeout(goingBack);
  goingBack = null;
}

function navigate() {
  wentBack();
  if (!catalog) return;
  const {app: a, params} = linkedApp();
  if (a) {
    inspect(a, params.get('variant') || theme, params.get('icon'));
    return;
  }
  opening++;
  showLoading(false);
  if (dialog.open) {
    cancelDownload();
    dialog.close();
    // If the card is gone, stay at what was used last, such as Next. The browser has just given it the focus again.
    const used = document.activeElement === document.body ? search : document.activeElement;
    const back = lastCard?.isConnected ? lastCard : lastCard ? used : $('#browse');
    back.focus({preventScroll:true});
    back.scrollIntoView({block:'nearest'});
    back.querySelector('.caption')?.scrollIntoView({block:'nearest'});
    lastCard = null;
  }
}

function closePreview() {
  if (goingBack) return;
  if (history.state?.gallery) {
    // If the browser never answers, Close works again after a second.
    goingBack = setTimeout(wentBack, 1000);
    history.back();
  } else {
    history.replaceState(null, '', location.pathname + location.search + (lastCard ? '#apps' : '#top'));
    navigate();
  }
}

function note(msg, tone) {
  const feedback = $('#feedback');
  clearTimeout(feedbackTimer);
  feedback.className = 'rfs-toast is-' + tone;
  feedback.hidden = false;
  feedback.textContent = msg;
  feedbackTimer = setTimeout(() => feedback.hidden = true, tone === 'fail' ? 5600 : 2100);
}
async function copy(text, label) {
  try {
    await navigator.clipboard.writeText(text);
    note(label, 'ok');
  } catch {
    const selection = window.getSelection();
    if (text === variant.copySnippet && selection) {
      $('#snippet').open = true;
      $('#code').scrollIntoView({block:'center'});
      selection.selectAllChildren($('#code'));
      note('Text selected. Use your device’s Copy command.', 'info');
    } else if (text === location.href) note('Copy the link from your address bar.', 'info');
    else note('Clipboard unavailable. The color is ' + text + '.', 'fail');
  }
}

function step(delta) {
  const pool = visible.includes(selected) && visible.length > 1 ? visible : catalog.apps;
  inspect(pool[(pool.indexOf(selected) + delta + pool.length) % pool.length], variant.id);
}

function cancelDownload() {
  activeDownload?.abort();
  activeDownload = null;
  $('#pack').removeAttribute('aria-busy');
  packLabel.textContent = 'Download ZIP';
}

$('#pack').addEventListener('click', async e => {
  if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault();
  if (activeDownload) return;
  const link = e.currentTarget;
  const controller = activeDownload = new AbortController();
  link.setAttribute('aria-busy', 'true');
  packLabel.textContent = 'Preparing ZIP…';
  try {
    const response = await fetch(link.href, {signal:controller.signal});
    if (!response.ok) throw Error(response.status);
    const data = await response.blob();
    if (controller.signal.aborted) return;
    if (data.size !== selected.download.bytes) throw Error('Incomplete file');
    const save = el('a');
    save.href = URL.createObjectURL(data);
    save.download = link.download;
    save.click();
    setTimeout(() => URL.revokeObjectURL(save.href), 30000);
    note('Download started for ' + selected.name + '.', 'ok');
  } catch {
    if (!controller.signal.aborted) note('ZIP unavailable. Try again or open the files on GitHub.', 'fail');
  } finally {
    if (activeDownload === controller) cancelDownload();
  }
});

$('#app-select').addEventListener('change', e => inspect(catalog.apps.find(a => a.slug === e.target.value), variant.id));
$('#detail-theme').addEventListener('click', e => {
  const button = e.target.closest('button');
  if (button) renderSample(button.dataset.variant);
});
const studies = {
  'cyclorama-dawn': ['afterglow','An orange sunrise reflected in an alpine lake.'],
  'cyclorama-steel': ['stillwater','Blue mountain ridges reflected in a still lake.'],
  'cyclorama-day': ['alpine-day','A sunlit alpine lake beneath snow-covered peaks.']
};

function choosePalette(e) {
  const button = e.target.closest('button');
  if (!button || theme === button.dataset.variant) return;
  theme = button.dataset.variant;
  labelVariant($('#gallery-theme'), theme);
  labelVariant($('#lights'), theme);
  const [file, description] = studies[theme];
  const path = 'assets/landscapes/' + file, full = path + '.webp?v=3.3.2';
  $('#light-study').srcset = path + '-1280.webp?v=3.3.2 1280w, ' + full + ' 1920w';
  $('#light-study').src = full;
  $('#light-study').alt = description;
  $('#inspector').href = '#app=vscode&variant=' + theme;
  if (catalog) selectPage(page);
}
$('#lights').addEventListener('click', choosePalette);
$('#gallery-theme').addEventListener('click', choosePalette);
$('#inspector').addEventListener('click', e => {
  if (!catalog || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  openApp(catalog.apps.find(a => a.slug === 'vscode'), theme, e.currentTarget);
});
// Pointing at a preview fetches the details early, so opening it feels immediate.
for (const target of [list, $('#inspector')]) {
  for (const type of ['pointerover', 'focusin']) {
    target.addEventListener(type, () => { if (catalog) loadDetails().catch(() => {}); }, {once:true});
  }
}
$('#browse').addEventListener('click', () => requestAnimationFrame(() => {
  $('#apps').scrollIntoView();
  search.focus({preventScroll:true});
}));
$('#prev-app').addEventListener('click', () => step(-1));
$('#next-app').addEventListener('click', () => step(1));
$('#close').addEventListener('click', closePreview);
dialog.addEventListener('cancel', e => { e.preventDefault(); closePreview(); });
function onBackdrop(e) {
  if (e.target !== dialog) return false;
  const box = dialog.getBoundingClientRect();
  return e.clientX < box.left || e.clientX > box.right || e.clientY < box.top || e.clientY > box.bottom;
}
let backdropPress = false;
dialog.addEventListener('pointerdown', e => { backdropPress = e.isPrimary && onBackdrop(e); });
dialog.addEventListener('pointercancel', () => { backdropPress = false; });
dialog.addEventListener('click', e => {
  if (backdropPress && onBackdrop(e)) closePreview();
  backdropPress = false;
});
$('#share').addEventListener('click', () => copy(location.href, 'Preview link copied.'));
$('#copy').addEventListener('click', () => copy(variant.copySnippet, 'Snippet copied.'));
$('#copy-theme').addEventListener('click', () => copy(variant.copySnippet, 'Theme code copied.'));
$('#save').addEventListener('click', () => triggerDownload(deriveDownloadFilename(selected, variant), variant.copySnippet));
// Keyboard users can continue from the first result. Pointer users can
// page repeatedly without having their scroll position reset.
$('#previous').addEventListener('click', e => selectPage(page - 1, e.detail === 0));
$('#next').addEventListener('click', e => selectPage(page + 1, e.detail === 0));
search.addEventListener('input', () => { if (catalog) selectPage(0); });
category.addEventListener('change', () => { if (catalog) selectPage(0); });
$('#reset').addEventListener('click', () => {
  search.value = category.value = '';
  selectPage(0);
  search.focus();
});
document.addEventListener('keydown', e => {
  if (dialog.open || e.ctrlKey || e.altKey || e.metaKey || e.key !== '/' || e.target.closest('input,select,textarea,[contenteditable]')) return;
  e.preventDefault();
  $('#apps').scrollIntoView();
  search.focus({preventScroll:true});
});
window.addEventListener('hashchange', navigate);
$('#reload').addEventListener('click', () => {
  if (!catalog) return load();
  // The theme list is here. Only the preview has to be loaded again.
  $('#listing-error').hidden = true;
  (lastCard?.isConnected ? lastCard : search).focus({preventScroll:true});
  navigate();
});

async function load() {
  const attempt = ++loadAttempt;
  $('#listing-error').hidden = true;
  countLabel.textContent = 'Loading themes…';
  try {
    const response = await fetch('assets/catalog-index.json?v=1.3.3');
    if (!response.ok) throw Error(response.status);
    const data = await response.json();
    if (!data.apps?.length || !data.categories?.length) throw Error('Empty catalog');
    catalog = data;
    // Use the visible labels as the size reference even when a shorter item is selected.
    appNames = catalog.apps.map(a => a.name);
    categoryNames = catalog.categories.map(c => c.name);
    packageSize = reserve($('#package-size'), ...new Set(catalog.apps.map(a => sizeLabel(a.download))));
    appTitle = reserve($('#detail-title'), ...appNames);
    categoryTitle = reserve($('#detail-category'), ...categoryNames);
    paletteTitle = reserve($('#color-name'), ...catalog.apps[0].variants.map(v =>
      v.name + ' · ' + (v.mode === 'light' ? 'Light' : 'Dark')));
    $('#inspector').href = '#app=vscode&variant=' + theme;
    const categories = catalog.categories.map(c => new Option(c.name + ' (' + c.count + ')', c.name));
    category.replaceChildren(new Option('All categories', ''), ...categories);
    const options = [...catalog.apps].sort((a,b) => a.name.localeCompare(b.name)).map(a => new Option(a.name, a.slug));
    $('#app-select').replaceChildren(...options);
    selectPage(0);
    navigate();
    if (attempt > 1 && !dialog.open) search.focus();
  } catch {
    catalog = null;
    $('#listing-error').hidden = false;
    countLabel.textContent = 'Theme list unavailable.';
    if (attempt > 1) $('#reload').focus();
  }
}
load();
})();
