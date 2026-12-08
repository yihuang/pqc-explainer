/* ============================================================
   分步揭示引擎
   - 每张图独立步进；[data-at=n] 从第 n 步起可见，[data-until=n] 到第 n 步为止
   - 支持自动播放、键盘、节点指示、reduced-motion 降级
   - ?still=N 可定格任意一步（供截图/视频抽帧）
   ============================================================ */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var stillParam = new URLSearchParams(location.search).get("still");

  function initFig(fig) {
    var steps = parseInt(fig.dataset.steps || "0", 10);
    if (!steps) return;

    var body = fig.querySelector(".fig-body");
    var ctrl = fig.querySelector(".fig-ctrl");
    if (!body || !ctrl) return;

    var nodes = body.querySelectorAll("[data-at],[data-until]");
    var cur = steps;   // 默认展示完整形态：静态可读、可截图、可打印
    var timer = null;

    var dots = document.createElement("div");
    dots.className = "dots";
    for (var i = 0; i < steps; i++) {
      var d = document.createElement("i");
      d.className = "dot";
      dots.appendChild(d);
    }

    ctrl.innerHTML =
      '<button class="btn prev" type="button">← 上一步</button>' +
      '<button class="btn next" type="button">下一步 →</button>' +
      '<button class="btn play" type="button">▶ 从头播放</button>';
    ctrl.appendChild(dots);
    var count = document.createElement("span");
    count.className = "count";
    ctrl.appendChild(count);

    var prev = ctrl.querySelector(".prev");
    var next = ctrl.querySelector(".next");
    var play = ctrl.querySelector(".play");

    function render(animate) {
      nodes.forEach(function (el) {
        var at = parseInt(el.dataset.at || "1", 10);
        var until = el.dataset.until ? parseInt(el.dataset.until, 10) : Infinity;
        var visible = cur >= at && cur <= until;
        if (animate === false) el.style.transition = "none";
        el.classList.toggle("on", visible);
        if (animate === false) { void el.offsetWidth; el.style.transition = ""; }
      });
      var ds = dots.children;
      for (var i = 0; i < ds.length; i++) ds[i].classList.toggle("on", i < cur);
      count.textContent = cur + " / " + steps;
      prev.disabled = cur <= 1;
      next.disabled = cur >= steps;
      if (cur >= steps) stop();
      fig.dataset.cur = cur;
    }

    function goto(n) {
      cur = Math.max(1, Math.min(steps, n));
      render(true);
    }
    function stop() {
      if (timer) { clearInterval(timer); timer = null; play.textContent = "▶ 从头播放"; }
    }
    function start() {
      stop();
      if (cur >= steps) { cur = 1; render(true); }
      play.textContent = "❚❚ 暂停";
      timer = setInterval(function () {
        if (cur >= steps) { stop(); return; }
        goto(cur + 1);
      }, 2300);
    }

    prev.addEventListener("click", function () { stop(); goto(cur - 1); });
    next.addEventListener("click", function () { stop(); goto(cur + 1); });
    play.addEventListener("click", function () { timer ? stop() : start(); });

    // 鼠标悬停时接管方向键
    var hovered = false;
    fig.addEventListener("mouseenter", function () { hovered = true; fig.dataset.active = "1"; });
    fig.addEventListener("mouseleave", function () { hovered = false; delete fig.dataset.active; });
    fig.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight" || e.key === " ") { e.preventDefault(); stop(); goto(cur + 1); }
      if (e.key === "ArrowLeft") { e.preventDefault(); stop(); goto(cur - 1); }
    });
    fig.__keys = true;

    if (stillParam) { cur = Math.max(1, Math.min(steps, parseInt(stillParam, 10) || steps)); }
    render(!reduceMotion);

  }

  document.querySelectorAll(".fig[data-steps]").forEach(initFig);

  // 全局方向键：作用于视口中央附近的图
  document.addEventListener("keydown", function (e) {
    if (e.target.matches("input,textarea,select")) return;
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
    var figs = Array.prototype.slice.call(document.querySelectorAll(".fig[data-steps]"));
    if (!figs.length) return;
    var mid = window.innerHeight / 2;
    var best = null, bestD = Infinity;
    figs.forEach(function (f) {
      var r = f.getBoundingClientRect();
      if (r.top > window.innerHeight || r.bottom < 0) return;
      var d = Math.abs((r.top + r.bottom) / 2 - mid);
      if (d < bestD) { bestD = d; best = f; }
    });
    if (best) {
      e.preventDefault();
      best.querySelector(e.key === "ArrowRight" ? ".next" : ".prev").click();
    }
  });

  // 侧栏当前章节高亮
  var here = document.body.dataset.chapter;
  if (here) {
    var link = document.querySelector('.side a[data-ch="' + here + '"]');
    if (link) link.classList.add("here");
  }
})();
