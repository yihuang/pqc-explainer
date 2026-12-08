#!/usr/bin/env node
/**
 * 把 content/*.html 片段 + figures/*.svg 拼成 site/ 下的独立页面。
 * 零依赖。用法：node build.mjs [--watch]
 */
import { readFileSync, writeFileSync, existsSync, mkdirSync, readdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = dirname(fileURLToPath(import.meta.url));
const SITE = join(ROOT, "site");

const CHAPTERS = [
  { id: "index",  file: "index",  nav: "封面与目录",       title: "后量子签名 · 从一次一签到超树" },
  { id: "ch0",    file: "ch0",    nav: "为什么是现在",     title: "你手里的私钥，正在过期" },
  { id: "ch1",    file: "ch1",    nav: "签名的最小骨架",   title: "签名到底在证明什么" },
  { id: "ch2",    file: "ch2",    nav: "Lamport：拆到比特", title: "Lamport：把不可伪造拆成比特" },
  { id: "ch3",    file: "ch3",    nav: "Winternitz：哈希链", title: "Winternitz：哈希链就是计数器" },
  { id: "ch4",    file: "ch4",    nav: "树与状态的诅咒",   title: "Merkle 树与状态的诅咒" },
  { id: "ch5",    file: "ch5",    nav: "SLH-DSA：超树",    title: "SLH-DSA：把状态彻底扔掉" },
  { id: "ch6",    file: "ch6",    nav: "ML-DSA：另一个宇宙", title: "ML-DSA：格上的另一种答案" },
  { id: "ch7",    file: "ch7",    nav: "决策矩阵",         title: "那么，你的链该选哪个" },
  { id: "glossary", file: "glossary", nav: "术语表", title: "术语表：每个词只用一个意思" },
  { id: "gallery", file: "gallery", nav: "图集 · 全部素材", title: "图集：全部可视化素材" },
];

const SECTIONS = {
  ch0: "第一部 · 问题的形状",
  ch1: "第一部 · 问题的形状",
  ch2: "第二部 · 只信哈希",
  ch3: "第二部 · 只信哈希",
  ch4: "第二部 · 只信哈希",
  ch5: "第二部 · 只信哈希",
  ch6: "第三部 · 另一条路",
  ch7: "第三部 · 另一条路",
};

/** 扫描 content/ 里所有图形块，生成图集页 */
function buildGallery() {
  const dir = join(ROOT, "content");
  const files = readdirSync(dir).filter((f) => /^ch\d+\.html$/.test(f)).sort();
  const re = /<figure class="fig" data-steps="(\d+)" data-label="([^"]+)"\s+data-claim="([^"]*)"[^>]*>\s*<!--FIG:([\w.-]+)-->/g;
  let out = `<div class="eyebrow">附录</div>
<h1>图集：<em>全部可视化素材</em></h1>
<p class="lede">这一套图是后续视频化的分镜底稿。每张都是独立 SVG（<span class="mono">figures/*.svg</span>），可单独取出放进动画工程；这里连成一片，方便一次看完全部。</p>
<p>每张图默认停在<strong>完整形态</strong>。点「从头播放」可以看它怎么一层层长出来——<strong>那个顺序就是将来视频的分镜顺序</strong>。</p>
`;
  let n = 0;
  for (const f of files) {
    const html = readFileSync(join(dir, f), "utf8");
    let m;
    re.lastIndex = 0;
    while ((m = re.exec(html))) {
      const [, steps, label, claim, name] = m;
      const svg = readFileSync(join(ROOT, "figures", name + ".svg"), "utf8")
        .replace(/<\?xml[^>]*\?>/, "").trim();
      out += `<h3 class="gal-h" style="margin-top:2.6em">${esc(label)}　<span class="mono">${f.replace(".html","")} · ${esc(name)}.svg</span></h3>
<figure class="fig" data-steps="${steps}" id="fig-${name}">
  <div class="fig-head"><span class="fig-label">${esc(label)}</span><span class="fig-claim">${claim}</span></div>
  <div class="fig-body">${svg}</div>
  <div class="fig-ctrl"></div>
</figure>`;
      n++;
    }
  }
  console.log(`  图集收录 ${n} 张`);
  return out;
}

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

/** 解析 <figure class="fig" data-*><!--FIG:name--></figure> */
function buildFigures(html) {
  const out = html.replace(
    /<figure class="fig"([^>]*)>\s*<!--FIG:([\w.-]+)-->\s*<\/figure>/g,
    (_, attrs, name) => {
      const get = (k) => {
        const m = attrs.match(new RegExp(`data-${k}="([^"]*)"`));
        return m ? m[1] : "";
      };
      const path = join(ROOT, "figures", name + ".svg");
      if (!existsSync(path)) {
        throw new Error(`缺少图形文件 figures/${name}.svg`);
      }
      const svg = readFileSync(path, "utf8").replace(/<\?xml[^>]*\?>/, "").trim();
      const steps = get("steps");
      const label = get("label");
      const claim = get("claim");
      const note = get("note");
      if (!steps) throw new Error(`figures/${name} 缺少 data-steps`);
      return `<figure class="fig" data-steps="${steps}" id="fig-${name}">
  <div class="fig-head"><span class="fig-label">${esc(label)}</span><span class="fig-claim">${claim}</span></div>
  <div class="fig-body">${svg}</div>
  <div class="fig-ctrl"></div>
${note ? `  <div class="fig-note">${note}</div>\n` : ""}</figure>`;
    }
  );
  const leftover = out.match(/<!--FIG:[\w.-]+-->/g);
  if (leftover) {
    throw new Error(`图形占位符缺少 <figure> 包裹：${leftover.join(", ")}`);
  }
  return out;
}

function sidebar(active) {
  let out = `<aside class="side">
  <a class="brand" href="index.html">后量子签名教程<small>面向区块链工程师的可视化长文</small></a>
  <nav><ol>`;
  let lastSect = null;
  for (const c of CHAPTERS) {
    if (c.id === "index" || c.id === "gallery" || c.id === "glossary") continue;
    const sect = SECTIONS[c.id];
    if (sect && sect !== lastSect) {
      out += `</ol><div class="sect">${sect}</div><ol>`;
      lastSect = sect;
    }
    out += `<li><a href="${c.id}.html" data-ch="${c.id}"${c.id === active ? ' class="here"' : ""}>${esc(c.nav)}</a></li>`;
  }
  out += `</ol><div class="sect">附录</div><ol class="appendix"><li><a href="glossary.html" data-ch="glossary"${active === "glossary" ? ' class="here"' : ""}>术语表</a></li><li><a href="gallery.html" data-ch="gallery"${active === "gallery" ? ' class="here"' : ""}>图集 · 全部素材</a></li></ol></nav></aside>`;
  return out;
}

function pager(active) {
  const i = CHAPTERS.findIndex((c) => c.id === active);
  const prev = CHAPTERS[i - 1];
  const next = CHAPTERS[i + 1];
  const parts = [];
  if (prev)
    parts.push(
      `<a class="prev" href="${prev.id}.html"><span class="dir">← 上一章</span><span class="ttl">${esc(prev.title)}</span></a>`
    );
  if (next)
    parts.push(
      `<a class="next" href="${next.id}.html"><span class="dir">下一章 →</span><span class="ttl">${esc(next.title)}</span></a>`
    );
  return parts.length ? `<nav class="pager">${parts.join("")}</nav>` : "";
}

function page(ch, body) {
  const isIndex = ch.id === "index";
  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(ch.title)} · 后量子签名</title>
<meta name="description" content="面向区块链工程师的后量子签名可视化教程：Lamport、Winternitz、XMSS、SLH-DSA、ML-DSA。">
<link rel="stylesheet" href="assets/base.css">
</head>
<body data-chapter="${ch.id}">
<div class="wrap${isIndex ? " solo" : ""}">
${isIndex ? "" : sidebar(ch.id)}
<main class="main">
${isIndex ? body : `<article>\n${body}\n${pager(ch.id)}\n</article>`}
</main>
</div>
<script src="assets/fig.js"></script>
</body>
</html>`;
}

function build() {
  mkdirSync(SITE, { recursive: true });
  let n = 0;
  for (const ch of CHAPTERS) {
    if (ch.id === "gallery") {
      writeFileSync(join(SITE, "gallery.html"), page(ch, buildGallery()));
      n++;
      continue;
    }
    const src = join(ROOT, "content", ch.file + ".html");
    if (!existsSync(src)) {
      console.warn(`! 跳过 ${ch.id}（content/${ch.file}.html 不存在）`);
      continue;
    }
    const html = buildFigures(readFileSync(src, "utf8"));
    writeFileSync(join(SITE, ch.id + ".html"), page(ch, html));
    n++;
  }
  console.log(`✓ 构建 ${n} 个页面 → site/`);
}

build();

if (process.argv.includes("--watch")) {
  const { watch } = await import("node:fs");
  let t = null;
  for (const dir of ["content", "figures"]) {
    watch(join(ROOT, dir), () => {
      clearTimeout(t);
      t = setTimeout(() => {
        try { build(); } catch (e) { console.error(e.message); }
      }, 120);
    });
  }
  console.log("… 监听 content/ figures/");
}
