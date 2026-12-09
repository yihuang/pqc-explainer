"""Chinese edition of the web page (web/zh.html)."""

import json
import os
import shutil

import make_web as W

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")
WEB = os.path.join(ROOT, "web")


def main():
    T = json.load(open(os.path.join(OUT, "timing_zh.json")))
    chapters, lines = [], []
    for a in T["acts"]:
        if a["id"] != "title":
            chapters.append({"n": a["num"], "t": a["title"], "s": round(a["start"], 3),
                             "d": round(a["dur"], 3)})
        for l in a["lines"]:
            lines.append({"s": round(a["start"] + l["start"], 3),
                          "d": round(l["dur"] + 0.35, 3),
                          "x": l["text"]})
    total = T["duration"]
    mm, ss = int(total // 60), int(total % 60)
    html = (W.TEMPLATE
            .replace('<html lang="en">', '<html lang="zh-CN">')
            .replace("<title>A Signature From Nothing — hash-based signatures</title>",
                     "<title>无中生有的签名 — 基于哈希的签名</title>")
            .replace("hash-based cryptography · from first principles",
                     "基于哈希的密码学 · 从第一性原理出发")
            .replace(">A Signature From Nothing</h1>", ">无中生有的签名</h1>")
            .replace("<b>__DURATION__</b> runtime", "<b>__DURATION__</b> 片长")
            .replace("<b>__NCHAPTERS__</b> chapters", "<b>__NCHAPTERS__</b> 章")
            .replace("<b>__NLINES__</b> narrated lines", "<b>__NLINES__</b> 句旁白")
            .replace('<a href="zh.html">中文</a>', '<a href="index.html">English</a>')
            .replace("<span>Transcript</span>", "<span>文稿</span>")
            .replace('>copy<', '>复制<')
            .replace(">copied<", ">已复制<")
            .replace("'copied'", "'已复制'")
            .replace("'ctrl+c'", "'请按 Ctrl+C'")
            .replace("textContent='copy'", "textContent='复制'")
            .replace('download the film', '下载影片')
            .replace('Source: FIPS 205 (SLH-DSA), RFC 8391 (XMSS), Lamport 1979, Merkle 1979.',
                     '依据：FIPS 205（SLH-DSA）、RFC 8391（XMSS）、Lamport 1979、Merkle 1979。')
            .replace('space play/pause · ← → ±5 s · C subtitles · F fullscreen · 0–9 chapters',
                     '空格 播放/暂停 · ← → ±5 秒 · C 字幕 · F 全屏 · 0–9 章节')
            .replace('aria-label="play"', 'aria-label="播放"')
            .replace('aria-label="seek"', 'aria-label="进度"')
            .replace('aria-label="subtitles"', 'aria-label="字幕"')
            .replace('aria-label="speed"', 'aria-label="倍速"')
            .replace('aria-label="fullscreen"', 'aria-label="全屏"')
            .replace('src="film.mp4"', 'src="film-zh.mp4"')
            .replace('poster="poster.png"', 'poster="poster-zh.png"')
            .replace('<a href="film.mp4" download>', '<a href="film-zh.mp4" download>')
            .replace("__CHAPTERS__", json.dumps(chapters, ensure_ascii=False))
            .replace("__LINES__", json.dumps(lines, ensure_ascii=False))
            .replace("__DURATION_S__", f"{total:.2f}")
            .replace("__DURATION__", f"{mm}:{ss:02d}")
            .replace("__NLINES__", str(len(lines)))
            .replace("__NCHAPTERS__", str(len(chapters))))
    with open(os.path.join(WEB, "zh.html"), "w") as f:
        f.write(html)
    shutil.copyfile(os.path.join(OUT, "hash-based-signatures-zh.mp4"),
                    os.path.join(WEB, "film-zh.mp4"))
    shutil.copyfile(os.path.join(OUT, "poster_zh.png"),
                    os.path.join(WEB, "poster-zh.png"))
    print("web/zh.html", len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
