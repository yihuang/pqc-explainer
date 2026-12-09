# 后量子签名 · 图文教程

> **English film:** [A Signature From Nothing](https://yihuang.github.io/pqc-explainer/) — 12:37,
> **中文版:** [无中生有的签名](https://yihuang.github.io/pqc-explainer/zh.html) — 13:04，中文配音与全中文画面
> hash-based signatures from Lamport (1979) to SLH-DSA (2024). Source and build steps in
> [`video/`](video/README.md); the web edition is published by GitHub Pages from
> `video/web` on every push to `main`.


面向**区块链工程师**的后量子签名可视化长文。主线是：如果手上只剩一个哈希函数，怎么造出数字签名，
以及为什么最后是 `7 856` 字节。

```
Lamport → Winternitz(WOTS⁺) → Merkle/XMSS → SLH-DSA   ← 主线，只用哈希
                                          ↘ ML-DSA      ← 对照组，换成格
```

## 怎么看

```bash
node build.mjs          # 生成 site/*.html
open site/index.html    # 直接双击也能看，无需服务器、无外部依赖
```

开发时加 `--watch` 会监听 `content/` 与 `figures/` 自动重建。

- 共 **8 章 + 图集**，10 张分步 SVG 动画。
- 每张图默认停在**完整形态**；点「从头播放」看它逐步长出来（← → 键也可）。
- `site/ch3.html?still=4` 可以把任意一章的图定格在第 4 步，便于截图。

## 目录

| 路径 | 内容 |
|---|---|
| `content/ch0..ch7.html` | 正文（HTML 片段，构建时套模板） |
| `figures/*.svg` | 10 张独立可视化素材，**可直接拿去贴进动画工程** |
| `site/` | 构建产物（自包含，可整目录拷走） |
| `build.mjs` | 零依赖构建：注入 SVG、生成侧栏/翻页/图集 |
| `tools/qa.py` | 把每张 SVG 按步骤渲染成 PNG，用于目检与视频抽帧 |
| `docs/outline.md` | 系列设计说明：为什么这样排、视觉规则 |
| `docs/facts.md` | 事实卡：每个数字的出处（FIPS 204/205、EIP-8051/7623、NIST IR 8547） |
| `docs/animation-spec.md` | 视频化交接：分镜、时长、逐帧说明 |

## 内容约定：术语只用一个意思

这套材料最容易让人卡住的不是数学，是**一个词指两样东西**。定下的规则：

| 词 | 唯一含义 | 禁止的替代 |
|---|---|---|
| 哈希链 / 链 | 第三、四章单独说"链"= 哈希链 | 不用"链上"指哈希链位置；区块链一律写全 |
| 叶子公钥 | 一片叶子上 67 个链终点，2 144 B | 不能说成"公钥" |
| 方案公钥 | 树的根 + 公开种子（XMSS 64 B / SLH-DSA 32 B）| 不能说成"公钥" |
| 链终点 | WOTS⁺ 链走满 15 次的值 | 不是"根" |
| 密钥 | 锁本身（私钥 / 公钥 / 一次性密钥）| **不再用"钥匙"**（已全文统一）|
| FORS 公钥 | FORS 的 16 B 输出 | 不是最终公钥 |
| 一次性 / 少次 | WOTS⁺ 一次性；FORS 少次 | 不把 FORS 说成一次性 |

完整清单见 [site/glossary.html](site/glossary.html)（构建产物）/ `content/glossary.html`。

**自查规则**：句子里"它 / 这个 / 那个"可能指两个东西时，把名词补全再读一遍。
最高频的三处：叶子公钥 vs 方案公钥、哈希链 vs 区块链、树的根 vs 链终点。

## 事实与可复算性

所有尺寸都给到公式级别，读者可用计算器复核。核心的一条：

```
签名 = n · [1 + k(a+1) + d(len + h′)]
```

对 FIPS 205 的**全部六组**参数精确命中（7 856 / 17 088 / 16 224 / 35 664 / 29 792 / 49 856）。
参数与出处见 `docs/facts.md`。

## 技术约定（改图前先读）

- SVG **不写 `<style>` 块**，全部用呈现属性 —— 否则内联进 HTML 后会污染整页样式。
- 分步揭示只用一个机制：把元素包进 `<g data-at="n" class="lift">`（n = 从第几步起出现）。
  也支持 `data-until="n"`（到第 n 步为止）。
- 每张图第一个子元素是满幅底色 `<rect fill="#0e131c">`，这样单独打开和嵌进页面观感一致。
- 图内 `id`（marker 等）加图名前缀，避免同页多图冲突。

## 内容约定：零件卡（`.part`）

每个**具名组件**在第一次被使用之前，必须有一张组件卡，固定四行：

| 行 | 回答的问题 |
|---|---|
| 是什么 | 它属于哪一类（构造 / 原型 / 标准方案 / 原语 / 机制）|
| 为什么 | 没有它之前，哪件事做不成 |
| 多大 | 一个能记住的数字 |
| 接口 | 它接在谁和谁之间、向上向下各交什么 |

另可加第五行解释名字里的符号（如 WOTS⁺ 的 `+`、XMSS 的 `eXtended`）。

**已覆盖**：WOTS⁺（ch3）、XMSS / LMS（ch4）、超树 / FORS（ch5）、hint（ch6）。
**新增章节时**：凡是在正文里出现一个读者可能没见过的专名，先补卡再写正文。
