"use strict";
(() => {
  const data = window.ICON_DATA;
  const $ = (id) => document.getElementById(id);
  if (!data) {
    $("error").hidden = false;
    return;
  }

  const LABEL = { outline: "Outline", solid: "Solid", color: "Color" };
  const INK = { light: "#1b2a33", dark: "#f2f5f6" }; // 背景ごとの初期色
  const SIZES = [16, 24, 32, 48, 64, 96];
  const STYLES = Object.keys(data.styles);
  // ink が null のときは、背景に合わせた初期色を使う
  const state = { q: "", category: "", style: "color", size: 64, bg: "light", ink: null };

  // ---- 部品 ----
  const el = (tag, props = {}, ...children) => {
    const node = Object.assign(document.createElement(tag), props);
    node.append(...children);
    return node;
  };

  // 表示用の SVG。名前は横の文字で示すので、読み上げからは外す。
  // 原文(copy・download に使う文字列)には手を加えない。
  const parser = new DOMParser();
  const cache = new Map();
  const picture = (source) => {
    if (!cache.has(source)) {
      const svg = document.importNode(parser.parseFromString(source, "image/svg+xml").documentElement, true);
      svg.querySelectorAll("title, desc").forEach((n) => n.remove());
      svg.setAttribute("aria-hidden", "true");
      cache.set(source, svg);
    }
    return cache.get(source).cloneNode(true);
  };

  // 単色アイコンの currentColor を指定色に置き換える。title・desc(出典)はそのまま残る。
  const recolor = (source, hex) => source.replace(/(\b(?:fill|stroke)=")currentColor(")/g, `$1${hex}$2`);

  // 表記の揺れをそろえる: 全角半角、大文字小文字、ひらがな・カタカナ、小書き、長音、旧字の「當」
  const SMALL = { "ぁ": "あ", "ぃ": "い", "ぅ": "う", "ぇ": "え", "ぉ": "お", "っ": "つ", "ゃ": "や", "ゅ": "ゆ", "ょ": "よ", "ゎ": "わ" };
  const normalize = (text) => text.normalize("NFKC").toLowerCase()
    .replace(/[ァ-ヶ]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0x60))
    .replace(/[ぁぃぅぇぉっゃゅょゎ]/g, (c) => SMALL[c])
    .replace(/當/g, "当")
    .replace(/[ー\-‐–—_・()（）]/g, "");
  const index = new Map(data.icons.map((icon) =>
    [icon, normalize([icon.name.ja, icon.name.en, icon.slug].join("\n"))]));

  const matches = () => {
    const words = state.q.split(/\s+/).map(normalize).filter(Boolean);
    return data.icons.filter((icon) =>
      (!state.category || icon.category === state.category) &&
      words.every((w) => index.get(icon).includes(w)));
  };

  const ink = () => state.ink || INK[state.bg];

  // ---- 一覧 ----
  const card = (icon) => {
    const styles = state.style === "all" ? STYLES.filter((s) => icon.svg[s]) : [state.style];
    const art = el("span", { className: "art" }, ...styles.map((s) => state.style === "all"
      ? el("span", { className: "sample" }, picture(icon.svg[s]), el("small", { textContent: LABEL[s] }))
      : picture(icon.svg[s])));
    const button = el("button", { type: "button", className: "card" }, art,
      el("span", { className: "name" }, el("b", { textContent: icon.name.ja }), el("small", { textContent: icon.name.en, lang: "en" })));
    button.dataset.slug = icon.slug;
    button.addEventListener("click", () => openDetail(icon));
    return el("li", {}, button);
  };

  const render = () => {
    const found = matches();
    const shown = found.filter((icon) => state.style === "all" || icon.svg[state.style]);
    const missing = found.length - shown.length;
    $("grid").replaceChildren(...shown.map(card));
    $("grid").classList.toggle("all", state.style === "all");
    $("empty").hidden = shown.length > 0;
    const narrowed = Boolean(state.q.trim() || state.category);
    $("count").textContent = (narrowed ? `${data.icons.length}題材中 ${shown.length}題材` : `${shown.length}題材`) +
      (missing ? `（ほかに ${missing}題材は${LABEL[state.style]}がありません）` : "");
    $("clear").hidden = !narrowed;
  };

  // サイズ・背景・色は一覧を作り直さずに反映する
  const applyView = () => {
    const app = $("app");
    app.dataset.bg = state.bg;
    app.style.setProperty("--size", `${state.size}px`);
    app.style.setProperty("--icon", ink());
    $("size-out").textContent = `${state.size}px`;
    $("ink").value = ink();
    $("ink").disabled = state.style === "color";
    $("ink-reset").disabled = state.style === "color" || !state.ink;
    const small = (state.style === "all" ? STYLES : [state.style]).filter((s) => state.size < data.styles[s]);
    const hints = [];
    if (state.style === "color") hints.push("Colorは配色が決まっているため、色は変えられません。");
    if (small.length) hints.push(`推奨サイズより小さい表示です（${small.map((s) => `${LABEL[s]}は${data.styles[s]}px以上`).join("、")}）。`);
    $("hint").textContent = hints.join("");
  };

  // ---- 詳細 ----
  const dialog = $("detail");
  let current = null; // { icon, style }

  const exported = () => {
    const source = current.icon.svg[current.style];
    const custom = current.style !== "color" && dialog.querySelector("[name=export]:checked").value === "custom";
    const hex = $("d-ink").value;
    return custom
      ? { text: recolor(source, hex), file: `${current.icon.slug}-${current.style}-${hex.slice(1)}.svg` }
      : { text: source, file: `${current.icon.slug}-${current.style}.svg` };
  };

  const message = (text, fail = false) => {
    $("d-msg").textContent = text;
    $("d-msg").classList.toggle("fail", fail);
  };

  const renderDetail = () => {
    const { icon, style } = current;
    const { text, file } = exported();
    const mono = style !== "color";
    const custom = text !== icon.svg[style];
    $("d-export").hidden = !mono;
    $("d-ink-out").textContent = $("d-ink").value;
    $("d-file").textContent = file;
    $("d-code").value = text;
    $("d-hint").textContent = `${LABEL[style]}の推奨サイズは${data.styles[style]}px以上です。` + (mono ? "" : "配色は固定です。");
    $("d-sizes").replaceChildren(...["light", "dark"].map((bg) => {
      const row = el("div", {}, ...SIZES.map((z) => {
        const svg = picture(text);
        svg.style.setProperty("--w", `${z}px`);
        return el("figure", {}, svg, el("figcaption", { textContent: z }));
      }));
      row.dataset.bg = bg;
      row.style.setProperty("--icon", custom ? $("d-ink").value : INK[bg]);
      return row;
    }));
    message("");
  };

  const openDetail = (icon) => {
    const styles = STYLES.filter((s) => icon.svg[s]);
    current = { icon, style: styles.includes(state.style) ? state.style : styles[0] };
    $("d-name").textContent = icon.name.ja;
    $("d-sub").textContent = `${icon.name.en} ／ ${data.categories[icon.category]} ／ ${icon.slug}`;
    $("d-style").replaceChildren($("d-style").querySelector("legend"), ...styles.map((s) => {
      const radio = el("input", { type: "radio", name: "d-style", value: s, checked: s === current.style });
      radio.addEventListener("change", () => { current.style = s; renderDetail(); });
      return el("label", {}, radio, el("span", {}, picture(icon.svg[s]), LABEL[s]));
    }));
    $("d-ink").value = state.ink || INK.light;
    dialog.querySelector(`[name=export][value=${state.ink ? "custom" : "original"}]`).checked = true;
    $("d-refs").replaceChildren(...icon.references.map((r) =>
      el("li", {}, el("a", { href: r.url, target: "_blank", rel: "noopener noreferrer", textContent: r.title }))));
    $("d-unverified").replaceChildren(...icon.unverified.map((t) => el("li", { textContent: t })));
    // 出典表示が必要な素材だけに出す
    const a = icon.attribution;
    $("d-attr").hidden = !a;
    $("d-attr").replaceChildren(...(a ? [`出典：${a.text}　原データのライセンス：`,
      el("a", { href: a.licenseUrl, target: "_blank", rel: "noopener noreferrer", textContent: a.license }),
      "。SVG内の出典の記載を消さないでください。"] : []));
    $("d-source").open = false;
    $("d-notes").open = false;
    renderDetail();
    dialog.showModal();
    dialog.scrollTop = 0;
  };

  const selectSource = () => {
    $("d-source").open = true;
    $("d-code").focus();
    $("d-code").select();
  };

  $("d-copy").addEventListener("click", async () => {
    const { text, file } = exported();
    message("");
    try {
      await navigator.clipboard.writeText(text);
      message(`${file} のSVGをコピーしました。`);
    } catch {
      // API がない、許可されないなど。成功とは表示せず、手でコピーできるようにする
      selectSource();
      message("自動でコピーできませんでした。下のソースを選択したので、Ctrl+C（Macは⌘C）でコピーしてください。", true);
    }
  });

  $("d-save").addEventListener("click", () => {
    const { text, file } = exported();
    const url = URL.createObjectURL(new Blob([text], { type: "image/svg+xml" }));
    const link = el("a", { href: url, download: file });
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
    message(`${file} のダウンロードを始めました。保存されないときは、下の「SVGのソース」を使ってください。`);
  });

  $("d-select").addEventListener("click", selectSource);
  $("d-close").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (e) => { if (e.target === dialog) dialog.close(); });
  dialog.querySelectorAll("[name=export]").forEach((r) => r.addEventListener("change", renderDetail));
  $("d-ink").addEventListener("input", () => {
    dialog.querySelector("[name=export][value=custom]").checked = true;
    renderDetail();
  });

  // ---- 操作 ----
  const chip = (value, label, count) => {
    const radio = el("input", { type: "radio", name: "category", value, defaultChecked: value === "" });
    return el("label", {}, radio, el("span", { textContent: `${label} ${count}` }));
  };
  $("category").append(chip("", "すべて", data.icons.length),
    ...Object.entries(data.categories).map(([k, v]) => chip(k, v, data.icons.filter((i) => i.category === k).length)));

  $("controls").addEventListener("submit", (e) => e.preventDefault());
  $("q").addEventListener("input", (e) => { state.q = e.target.value; render(); });
  $("category").addEventListener("change", (e) => { state.category = e.target.value; render(); });
  $("style").addEventListener("change", (e) => { state.style = e.target.value; render(); applyView(); });
  $("bg").addEventListener("change", (e) => { state.bg = e.target.value; applyView(); });
  $("size").addEventListener("input", (e) => { state.size = Number(e.target.value); applyView(); });
  $("ink").addEventListener("input", (e) => { state.ink = e.target.value; applyView(); });
  $("ink-reset").addEventListener("click", () => { state.ink = null; applyView(); $("ink").focus(); });
  $("clear").addEventListener("click", () => {
    state.q = state.category = $("q").value = "";
    $("category").querySelector("[value='']").checked = true;
    render();
    $("q").focus();
  });

  // ブラウザが前回の入力を復元しても、画面と状態がずれないようにする
  $("controls").reset();
  if (window.matchMedia("(max-width: 620px)").matches) $("view").open = false;
  if (data.held.length) $("held").textContent = `「${data.held.join("」「")}」は、利用条件などの確認が済むまで保留しているため、表示していません。`;
  $("app").hidden = false;
  render();
  applyView();
})();
