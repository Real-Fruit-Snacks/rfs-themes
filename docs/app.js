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
themeButton.addEventListener('click', async () => {
  const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
  try {
    localStorage.setItem('rfs-theme', next);
    localStorage.setItem('color-scheme', next);
  } catch {}
  if (reduced.matches || !document.startViewTransition) return setTheme(next);
  const rect = themeButton.getBoundingClientRect();
  const x = rect.left + rect.width / 2, y = rect.top + rect.height / 2;
  const radius = Math.ceil(Math.hypot(Math.max(x, innerWidth-x), Math.max(y, innerHeight-y)));
  const transition = document.startViewTransition(() => setTheme(next));
  try {
    await transition.ready;
    root.animate({clipPath: [0,radius].map(r => `circle(${r}px at ${x}px ${y}px)`)},
      {duration: 440, easing: 'ease-out', pseudoElement: '::view-transition-new(root)'});
  } catch { /* A second click can supersede the transition. */ }
});
window.addEventListener('storage', e => {
  if (['rfs-theme','color-scheme'].includes(e.key) && ['light','dark'].includes(e.newValue)
      && root.dataset.theme !== e.newValue) setTheme(e.newValue);
});
setTheme(root.dataset.theme);

const triggerDownload = (filename, content) => {
  const blob = new Blob([content.endsWith("\n") ? content : `${content}\n`], {
    type: "text/plain;charset=utf-8",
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
const limit = 9;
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
    && [a.name, a.slug, a.format, a.category, ...a.variants.map(v => v.file)]
      .some(value => value.toLowerCase().includes(query)));
  const pages = Math.ceil(visible.length / limit);
  page = Math.max(0, Math.min(pages - 1, index));
  const start = page * limit;
  $('#result-count').textContent = visible.length
    ? 'Showing ' + (start + 1) + '–' + Math.min(start + limit, visible.length) + ' of ' + visible.length
      + (visible.length === 1 ? ' app' : ' apps')
    : 'No apps match. Try a different name or clear the filters.';
  $('#reset').hidden = !query && !category.value;
  $('#pager').hidden = pages < 2;
  $('#page-number').textContent = 'Page ' + (page + 1) + ' of ' + pages;
  $('#previous').disabled = !page;
  $('#next').disabled = page + 1 >= pages;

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
    title.append(el('h3', a.name), el('span', a.category));
    row.append(title, $('#inspector svg').cloneNode(true));
    link.append(image, row);
    li.append(link);
    return li;
  });
  list.replaceChildren(...items);
  if (move) {
    $('#apps').scrollIntoView();
    list.querySelector('a')?.focus({preventScroll:true});
  }
}

function route(a, id) {
  return '#app=' + a.slug + '&variant=' + id;
}
function openApp(a, id, trigger) {
  lastCard = trigger;
  history.pushState({gallery:true}, '', route(a, id));
  inspect(a, id);
}

function renderSample(id) {
  variant = selected.variants.find(v => v.id === id) || selected.variants[0];
  labelVariant($('#detail-theme'), variant.id);
  $('#preview').src = $('#full-size').href = variant.preview;
  $('#preview').alt = selected.name + ' in ' + variant.name + ' with the theme colors below.';
  $('#color-name').textContent = variant.name + ' · ' + (variant.mode === 'light' ? 'Light' : 'Dark');
  $('#code-label').textContent = variant.copyLabel || 'Settings snippet';
  $('#language').textContent = variant.copyLang.toUpperCase();
  renderHighlightedCode($('#code'), variant.copySnippet, variant.copyLang);
  $('#swatches').replaceChildren(...variant.swatches.map(({hex, label}) => {
    const button = el('button');
    button.type = 'button';
    button.title = 'Copy ' + label + ' ' + hex;
    button.setAttribute('aria-label', button.title);
    const swatch = el('i');
    swatch.style.backgroundColor = hex;
    button.append(swatch, el('span', label), el('code', hex));
    button.addEventListener('click', () => copy(hex, hex + ' copied.'));
    return button;
  }));
  $('#feedback').hidden = true;
  if (location.hash !== route(selected, variant.id)) history.replaceState(history.state, '', route(selected, variant.id));
}

function inspect(a, id) {
  cancelDownload();
  selected = a;
  $('#detail-title').textContent = a.name;
  $('#detail-category').textContent = a.category;
  $('#app-select').value = a.slug;
  $('#setup-title').textContent = 'Install in ' + a.name;
  $('#format').textContent = a.format;
  $('#pack').href = a.download.path;
  $('#pack').download = a.download.path.split('/').pop();
  $('#package-size').textContent = 'All three themes · ' + (a.download.bytes < 1048576
    ? Math.ceil(a.download.bytes / 1024) + ' KB' : (a.download.bytes / 1048576).toFixed(1) + ' MB');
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
}

function navigate() {
  if (!catalog) return;
  const raw = location.hash.slice(1);
  const params = new URLSearchParams(raw);
  const slug = raw === 'inspector' ? 'vscode' : params.get('app') || raw;
  const a = catalog.apps.find(t => t.slug === slug);
  if (a) {
    inspect(a, params.get('variant') || theme);
  } else if (dialog.open) {
    cancelDownload();
    dialog.close();
    const back = lastCard?.isConnected ? lastCard : $('#browse');
    back.focus({preventScroll:true});
    lastCard = null;
  }
}

function closePreview() {
  if (history.state?.gallery) history.back();
  else {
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
  $('#pack span').textContent = 'Download ZIP';
}

$('#pack').addEventListener('click', async e => {
  if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault();
  if (activeDownload) return;
  const link = e.currentTarget;
  const controller = activeDownload = new AbortController();
  link.setAttribute('aria-busy', 'true');
  $('#pack span').textContent = 'Preparing ZIP…';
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
$('#gallery-theme').addEventListener('click', e => {
  const button = e.target.closest('button');
  if (!button || theme === button.dataset.variant) return;
  theme = button.dataset.variant;
  labelVariant($('#gallery-theme'), theme);
  $('#inspector').href = '#app=vscode&variant=' + theme;
  if (catalog) selectPage(page);
});
$('#inspector').addEventListener('click', e => {
  if (!catalog || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  openApp(catalog.apps.find(a => a.slug === 'vscode'), theme, e.currentTarget);
});
$('#browse').addEventListener('click', () => requestAnimationFrame(() => {
  $('#apps').scrollIntoView();
  search.focus({preventScroll:true});
}));
$('#prev-app').addEventListener('click', () => step(-1));
$('#next-app').addEventListener('click', () => step(1));
$('#close').addEventListener('click', closePreview);
dialog.addEventListener('cancel', e => { e.preventDefault(); closePreview(); });
dialog.addEventListener('click', e => {
  if (e.target !== dialog) return;
  const box = dialog.getBoundingClientRect();
  if (e.clientX < box.left || e.clientX > box.right || e.clientY < box.top || e.clientY > box.bottom) closePreview();
});
$('#share').addEventListener('click', () => copy(location.href, 'Preview link copied.'));
$('#copy').addEventListener('click', () => copy(variant.copySnippet, 'Snippet copied.'));
$('#save').addEventListener('click', () => triggerDownload(deriveDownloadFilename(selected, variant), variant.copySnippet));
$('#previous').addEventListener('click', () => selectPage(page-1, true));
$('#next').addEventListener('click', () => selectPage(page+1, true));
search.addEventListener('input', () => { if (catalog) selectPage(0); });
category.addEventListener('change', () => { if (catalog) selectPage(0); });
$('#reset').addEventListener('click', () => {
  search.value = category.value = '';
  selectPage(0);
  search.focus();
});
document.addEventListener('keydown', e => {
  if (dialog.open || e.ctrlKey || e.altKey || e.metaKey || e.key !== '/' || e.target.closest('input,select,textarea,button')) return;
  e.preventDefault();
  $('#apps').scrollIntoView();
  search.focus({preventScroll:true});
});
window.addEventListener('hashchange', navigate);
$('#reload').addEventListener('click', load);

async function load() {
  const attempt = ++loadAttempt;
  $('#listing-error').hidden = $('#pager').hidden = true;
  $('#result-count').textContent = 'Loading themes…';
  try {
    const response = await fetch('assets/catalog.json?v=3.1.0');
    if (!response.ok) throw Error(response.status);
    catalog = await response.json();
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
    $('#result-count').textContent = 'Theme list unavailable.';
    if (attempt > 1) $('#reload').focus();
  }
}
load();
})();
