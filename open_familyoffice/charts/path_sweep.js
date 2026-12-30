/* The one sweep of the Monte Carlo path chart, from left to right (#4992).
 *
 * The chart is a finished static SVG in a <figure data-sweep="...">, which
 * open_familyoffice/charts/path_sweep.py draws. With no script, with reduced motion and in
 * print, that static chart shows. Otherwise this script does the following, once, when the
 * right half scrolls into view, and again on the Replay button:
 *
 * - It uncovers the paths ("mc-sweep") with a clip that grows to the right.
 * - It draws a dashed line at the front, with a dot on each path and one on the median.
 * - It writes the elapsed time and the median there in the readout ("mc-readout").
 * - At the end, it shows the labels ("mc-final") and one ring grows from the median's end.
 */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var SWEEP_MS = 4500;
  var PULSE_MS = 900;
  var SEEN = 0.4;  // the share of the right half in view that starts the sweep
  var BUTTON = "mt-2 rounded border border-slate-300 bg-white px-2 py-1 text-sm dark:border-slate-700 dark:bg-slate-900";

  function el(name, attrs, parent) {
    var node = document.createElementNS(NS, name);
    Object.keys(attrs).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    if (parent) { parent.appendChild(node); }
    return node;
  }

  // The height of a path at each step, from its data: "M390 150l7-3 7 2".
  function heights(path) {
    var n = path.getAttribute("d").match(/-?\d+/g).map(Number);
    var out = [n[1]];
    for (var i = 3; i < n.length; i += 2) { out.push(out[out.length - 1] + n[i]); }
    return out;
  }

  function setup(figure, index) {
    var svg = figure.querySelector("svg");
    var sweep = svg && svg.querySelector("g.mc-sweep");
    var final = svg && svg.querySelector("g.mc-final");
    var readout = svg && svg.querySelector("text.mc-readout");
    var d;
    try { d = JSON.parse(figure.getAttribute("data-sweep")); } catch (e) { return; }
    if (!sweep || !final || !readout || !d || d.x.length < 2) { return; }
    var L = d.box[0], T = d.box[1], W = d.box[2], H = d.box[3];
    var last = d.x.length - 1;
    var paths = Array.prototype.map.call(sweep.querySelectorAll("g.mc-paths path"), heights);

    var id = "mc-clip-" + index;
    var clip = el("clipPath", {id: id}, el("defs", {}, svg));
    var window_ = el("rect", {x: L, y: T, width: 0, height: H}, clip);
    var front = el("g", {visibility: "hidden"}, svg);
    var line = el("path", {"class": "line sneutral mc-edge"}, front);
    var dots = paths.map(function () { return el("circle", {r: 2, "fill-opacity": 0.6}, front); });
    var middle = el("circle", {"class": "ink ring", r: 5}, front);
    var ring = el("circle", {fill: "none", stroke: "var(--ink)", "stroke-width": 2, visibility: "hidden",
                             cx: d.x[last], cy: d.y[last]}, svg);
    var frame = null, played = false;

    // Show the chart at a share of the sweep, from 0 to 1.
    function show(share) {
      var x = d.x[0] + share * (d.x[last] - d.x[0]);
      var k = 0;
      while (k < last - 1 && d.x[k + 1] <= x) { k += 1; }
      var part = (x - d.x[k]) / (d.x[k + 1] - d.x[k]);
      function at(ys) { return ys[k] + part * (ys[k + 1] - ys[k]); }
      sweep.setAttribute("clip-path", "url(#" + id + ")");
      window_.setAttribute("width", x - L);
      final.setAttribute("visibility", "hidden");
      ring.setAttribute("visibility", "hidden");
      front.setAttribute("visibility", "visible");
      line.setAttribute("d", "M" + x + " " + T + "L" + x + " " + (T + H));
      dots.forEach(function (dot, i) {
        var y = at(paths[i]);
        dot.setAttribute("cx", x);
        dot.setAttribute("cy", y);
        dot.setAttribute("class", y <= d.base ? "fc3" : "fc2");
      });
      middle.setAttribute("cx", x);
      middle.setAttribute("cy", at(d.y));
      readout.textContent = d.text[k];
    }

    // Show the finished chart, as the page has it.
    function finish() {
      if (frame !== null) { cancelAnimationFrame(frame); frame = null; }
      sweep.removeAttribute("clip-path");
      final.removeAttribute("visibility");
      front.setAttribute("visibility", "hidden");
      ring.setAttribute("visibility", "hidden");
      readout.textContent = d.text[last];
    }

    function run(ms, step, done) {
      var start = null;
      function tick(now) {
        if (start === null) { start = now; }
        var share = Math.min((now - start) / ms, 1);
        if (share < 1) { step(share); frame = requestAnimationFrame(tick); } else { frame = null; done(); }
      }
      frame = requestAnimationFrame(tick);
    }

    function pulse() {
      finish();
      run(PULSE_MS, function (share) {
        ring.setAttribute("visibility", "visible");
        ring.setAttribute("r", 5 + 16 * share);
        ring.setAttribute("stroke-opacity", 0.7 * (1 - share));
      }, finish);
    }

    function play() {
      played = true;
      finish();
      show(0);
      run(SWEEP_MS, show, pulse);
    }

    var replay = document.createElement("button");
    replay.type = "button";
    replay.className = BUTTON;
    replay.textContent = "Replay";
    replay.addEventListener("click", play);
    figure.appendChild(replay);
    window.addEventListener("beforeprint", function () { played = true; finish(); });

    // Watch the right half, not the figure: on a phone the chart scrolls sideways, and the sweep
    // must not run out of sight. An empty box stands for it, because its lines can be flat.
    var half = el("rect", {x: L, y: T, width: W, height: H, fill: "none"}, svg);
    // The first sight of it sets the chart to the start, so the end doesn't flash before the sweep.
    var watch = new IntersectionObserver(function (entries) {
      var seen = entries[entries.length - 1];
      if (played) { watch.disconnect(); return; }
      if (seen.intersectionRatio >= SEEN) { watch.disconnect(); play(); } else if (seen.isIntersecting) { show(0); }
    }, {threshold: [0, SEEN]});
    watch.observe(half);
  }

  function init() {
    if (!("IntersectionObserver" in window) || window.matchMedia("(prefers-reduced-motion: reduce)").matches) { return; }
    Array.prototype.forEach.call(document.querySelectorAll("figure[data-sweep]"), setup);
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
