/* Hover, zoom and pan on the site's equity charts (#2758).
 *
 * Each chart is a static SVG in a <figure data-equity="...">. open_familyoffice/charts/zoom.py
 * gives the data and puts the chart's marks in three groups: "eq-plot" (the bands, lines and
 * trade marks), "eq-time" (the time axis) and "eq-ygrid" (the two y grid lines and labels).
 * This script changes only the page in the browser. With no script, the static chart shows.
 *
 * - Hover (mouse, pen or a tap): a guide line, a dot on the unit's and buy-and-hold's lines,
 *   and a box with the date and each growth of 1.
 * - Zoom, to at most 20 times: drag across the chart, or Ctrl or Cmd with the wheel (a
 *   trackpad pinch). A plain wheel still scrolls the page.
 * - Pan: a horizontal wheel, or Shift with the wheel, when zoomed.
 * - The buttons under the chart do the same from a keyboard. A double-click resets.
 */
(function () {
  "use strict";
  if (window.ofoEquityZoom) { return; }  // the page loads this script once a chart
  window.ofoEquityZoom = true;
  var NS = "http://www.w3.org/2000/svg";
  var MIN_POINTS = 5;  // the fewest periods a zoom shows
  // The most a zoom scales each axis. The SVG keeps its points to 0.1 px, so a deeper zoom
  // would show that rounding as steps in the lines.
  var MAX_ZOOM = 20;
  var DRAG_PX = 6;  // a shorter drag is a tap, which shows the hover
  var PAD = 0.05;  // the y range's room above and below the lines, as tearsheet.equity
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  var BUTTON = "rounded border border-slate-300 bg-white px-2 py-1 dark:border-slate-700 dark:bg-slate-900";
  var count = 0;

  function el(name, attrs, parent) {
    var node = document.createElementNS(NS, name);
    Object.keys(attrs).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    if (parent) { parent.appendChild(node); }
    return node;
  }

  // A log10 grid label, as labinacan's number(): two places and a true minus sign.
  function label(v) {
    var text = v.toFixed(2);
    if (parseFloat(text) === 0) { text = text.replace("-", ""); }
    return text.replace("-", "−");
  }

  function growth(log) {
    var w = Math.pow(10, log);
    return w >= 100 ? w.toFixed(1) : w.toFixed(3);
  }

  // A date label ("2020-01-02" or "2020-01-02 14:00") as a time in UTC, or null for "Start".
  function when(text) {
    var m = /^(\d{4})-(\d{2})-(\d{2})(?: (\d{2}):(\d{2}))?$/.exec(text);
    return m ? Date.UTC(+m[1], +m[2] - 1, +m[3], +(m[4] || 0), +(m[5] || 0)) : null;
  }

  // The time ticks of a window: the first kept point of each year, month or day in it,
  // thinned as charts/time_axis.py thins them, so that no two labels collide.
  function ticks(d, first, last, pxOf) {
    var t0 = when(d.t[first]) || when(d.t[Math.min(first + 1, last)]);
    var t1 = when(d.t[last]);
    if (t0 === null || t1 === null) { return []; }
    var days = (t1 - t0) / 864e5;
    var kind = days >= 730 ? "year" : days >= 60 ? "month" : "day";
    var steps = {year: [1, 2, 5, 10], month: [1, 2, 3, 6], day: [1, 2, 7, 14]}[kind];
    var limit = kind === "year" ? 12 : 8;
    var gap = kind === "year" ? 48 : kind === "month" ? 76 : 60;
    function keyOf(date) {
      var y = date.getUTCFullYear(), mo = date.getUTCMonth();
      return kind === "year" ? String(y) : kind === "month" ? y + "-" + mo : y + "-" + mo + "-" + date.getUTCDate();
    }
    // A year, month or day that starts before the window has no tick at the window's edge.
    var before = first > 0 && when(d.t[first - 1]);
    var keys = [], seen = {};
    if (before) { seen[keyOf(new Date(before))] = true; }
    for (var k = first; k <= last; k++) {
      var t = when(d.t[k]);
      if (t === null) { continue; }
      var date = new Date(t);
      var y = date.getUTCFullYear(), mo = date.getUTCMonth(), day = date.getUTCDate();
      var key = keyOf(date);
      if (seen[key]) { continue; }
      seen[key] = true;
      keys.push({k: k, y: y, mo: mo, day: day,
                 text: kind === "year" ? String(y) : kind === "month" ? MONTHS[mo] + " " + y : MONTHS[mo] + " " + day});
    }
    function aligned(c, s) {
      return kind === "year" ? c.y % s === 0 : kind === "month" ? c.mo % s === 0 : (c.day - 1) % s === 0;
    }
    var chosen = [];
    for (var i = 0; i < steps.length; i++) {
      chosen = keys.filter(function (c) { return aligned(c, steps[i]); });
      if (chosen.length <= limit) { break; }
    }
    var kept = [];
    chosen.forEach(function (c) {
      var x = pxOf(d.i[c.k]);
      if (!kept.length || x - kept[kept.length - 1].x >= gap) { kept.push({x: x, text: c.text}); }
    });
    return kept;
  }

  function setup(figure) {
    var svg = figure.querySelector("svg");
    var plot = svg && svg.querySelector("g.eq-plot");
    var d;
    try { d = JSON.parse(figure.getAttribute("data-equity")); } catch (e) { return; }
    if (!plot || !d || d.i.length < 2) { return; }
    count += 1;
    var L = d.box[0], T = d.box[1], W = d.box[2], H = d.box[3];
    var x0 = d.x[0], x1 = d.x[1], ylo = d.y[0], yhi = d.y[1];
    var time = svg.querySelector("g.eq-time");
    var ygrid = svg.querySelector("g.eq-ygrid");
    var yTexts = ygrid ? Array.prototype.slice.call(ygrid.querySelectorAll("text")) : [];
    var yOriginal = yTexts.map(function (t) { return t.textContent; });
    var dots = Array.prototype.slice.call(plot.querySelectorAll("circle"));
    var a = x0, b = x1;  // the window that shows, on the period index

    // The plot moves inside a group that clips it to the panel. The clip can't be on the
    // plot itself, because the plot's transform would move the clip too.
    var defs = el("defs", {}, svg);
    var clip = el("clipPath", {id: "eq-clip-" + count}, defs);
    el("rect", {x: L, y: T, width: W, height: H}, clip);
    var frame = el("g", {}, null);
    plot.parentNode.insertBefore(frame, plot);
    frame.appendChild(plot);
    var axis = el("g", {"class": "eq-ticks"}, null);
    frame.parentNode.insertBefore(axis, time || frame);

    var hover = el("g", {"pointer-events": "none", visibility: "hidden"}, svg);
    var guide = el("path", {"class": "axis", d: ""}, hover);
    var dotB = el("circle", {"class": "fneutral ring", r: 4}, hover);
    var dotU = el("circle", {"class": "fc1 ring", r: 4}, hover);
    var box = el("g", {}, hover);
    el("rect", {"class": "bg", style: "stroke:var(--axis)", width: 160, height: 54, rx: 4}, box);
    var lines = [0, 1, 2].map(function (n) {
      return el("text", {x: 8, y: 16 + 16 * n, "class": n === 0 ? "ink" : ""}, box);
    });
    var brush = el("rect", {"class": "fneutral", "fill-opacity": 0.2, y: T, height: H, width: 0, visibility: "hidden"}, svg);
    svg.style.touchAction = "pan-y";

    var controls = document.createElement("div");
    controls.className = "mt-2 flex flex-wrap items-center gap-2 text-sm text-slate-600 dark:text-slate-400";
    function button(text, act) {
      var node = document.createElement("button");
      node.type = "button";
      node.className = BUTTON;
      node.textContent = text;
      node.addEventListener("click", act);
      controls.appendChild(node);
      return node;
    }
    var out = button("Zoom out", function () { zoomAbout((a + b) / 2, 2); });
    var earlier = button("Earlier", function () { pan(-(b - a) / 2); });
    var later = button("Later", function () { pan((b - a) / 2); });
    var reset = button("Reset", function () { show(x0, x1); });
    var status = document.createElement("span");
    status.setAttribute("aria-live", "polite");
    controls.appendChild(status);
    figure.appendChild(controls);

    function full() { return a <= x0 && b >= x1; }
    function pxOf(i) { return L + (i - a) / (b - a) * W; }
    function indexAt(px) { return a + (px - L) / W * (b - a); }

    // The kept point nearest to period index x.
    function nearest(x) {
      var lo = 0, hi = d.i.length - 1;
      while (hi - lo > 1) {
        var mid = (lo + hi) >> 1;
        if (d.i[mid] <= x) { lo = mid; } else { hi = mid; }
      }
      return x - d.i[lo] <= d.i[hi] - x ? lo : hi;
    }

    function show(from, to) {
      var width = Math.max(to - from, Math.min(MIN_POINTS, x1 - x0), (x1 - x0) / MAX_ZOOM);
      var centre = (from + to) / 2;
      a = Math.max(x0, centre - width / 2);
      b = Math.min(x1, a + width);
      a = Math.max(x0, b - width);
      draw();
    }

    function zoomAbout(x, factor) {
      show(x - (x - a) * factor, x + (b - x) * factor);
    }

    function pan(by) {
      var width = b - a;
      var from = Math.min(Math.max(x0, a + by), x1 - width);
      show(from, from + width);
    }

    function draw() {
      hover.setAttribute("visibility", "hidden");
      var first = nearest(a), last = nearest(b);
      if (d.i[first] < a && first < last) { first += 1; }
      if (d.i[last] > b && last > first) { last -= 1; }
      while (axis.firstChild) { axis.removeChild(axis.firstChild); }
      if (full()) {
        plot.removeAttribute("transform");
        frame.removeAttribute("clip-path");
        dots.forEach(function (c) { c.removeAttribute("transform"); });
        if (time) { time.removeAttribute("display"); }
        yTexts.forEach(function (t, n) { t.textContent = yOriginal[n]; });
      } else {
        var m0 = Infinity, m1 = -Infinity;
        for (var k = first; k <= last; k++) {
          m0 = Math.min(m0, d.lo[k]);
          m1 = Math.max(m1, d.hi[k]);
        }
        var least = (yhi - ylo) / MAX_ZOOM / (1 + 2 * PAD);
        if (m1 - m0 < least) {
          var mid = (m0 + m1) / 2;
          m0 = mid - least / 2;
          m1 = mid + least / 2;
        }
        var span = m1 - m0;
        var lo = m0 - span * PAD, hi = m1 + span * PAD;
        var kx = (x1 - x0) / (b - a);
        var tx = L - kx * (L + (a - x0) / (x1 - x0) * W);
        var ky = (yhi - ylo) / (hi - lo);
        var ty = T + H - (ylo - lo) * H / (hi - lo) - ky * (T + H);
        plot.setAttribute("transform", "matrix(" + [kx, 0, 0, ky, tx, ty].join(" ") + ")");
        frame.setAttribute("clip-path", "url(#eq-clip-" + count + ")");
        dots.forEach(function (c) {
          var cx = c.getAttribute("cx"), cy = c.getAttribute("cy");
          c.setAttribute("transform", "translate(" + cx + " " + cy + ") scale(" + 1 / kx + " " +
                         1 / ky + ") translate(" + -cx + " " + -cy + ")");
        });
        if (time) { time.setAttribute("display", "none"); }
        if (yTexts.length === 2) {
          yTexts[0].textContent = label(m0);
          yTexts[1].textContent = label(m1);
        }
        ticks(d, first, last, pxOf).forEach(function (tick) {
          el("path", {"class": "grid", d: "M" + tick.x + " " + T + "L" + tick.x + " " + (T + H)}, axis);
          var text = el("text", {x: tick.x, y: T + H + 15, "class": "small", "text-anchor": "middle"}, axis);
          text.textContent = tick.text;
        });
      }
      var whole = full();
      out.disabled = reset.disabled = whole;
      earlier.disabled = a <= x0;
      later.disabled = b >= x1;
      [out, reset, earlier, later].forEach(function (n) { n.style.opacity = n.disabled ? 0.5 : 1; });
      status.textContent = whole
        ? "Drag across the chart to zoom to those dates."
        : "Showing " + d.t[first] + " to " + d.t[last] + ".";
    }

    function local(e) {
      var p = svg.createSVGPoint();
      p.x = e.clientX;
      p.y = e.clientY;
      var m = svg.getScreenCTM();
      return m ? p.matrixTransform(m.inverse()) : null;
    }

    // The y pixel of a log10 value in the window that shows.
    function pyOf(v) {
      if (full()) { return T + H - (v - ylo) / (yhi - ylo) * H; }
      var matrix = plot.transform.baseVal.consolidate();
      var raw = T + H - (v - ylo) / (yhi - ylo) * H;
      return matrix ? matrix.matrix.d * raw + matrix.matrix.f : raw;
    }

    function point(px) {
      var k = nearest(indexAt(Math.min(Math.max(px, L), L + W)));
      var x = pxOf(d.i[k]);
      if (x < L - 0.5 || x > L + W + 0.5) { hover.setAttribute("visibility", "hidden"); return; }
      var yu = pyOf(d.u[k]), yb = pyOf(d.b[k]);
      guide.setAttribute("d", "M" + x + " " + T + "L" + x + " " + (T + H));
      dotU.setAttribute("cx", x); dotU.setAttribute("cy", yu);
      dotB.setAttribute("cx", x); dotB.setAttribute("cy", yb);
      lines[0].textContent = d.t[k];
      lines[1].textContent = "This unit: " + growth(d.u[k]);
      lines[2].textContent = "Buy-and-hold: " + growth(d.b[k]);
      var bx = x + 12 + 160 > L + W ? x - 12 - 160 : x + 12;
      box.setAttribute("transform", "translate(" + bx + " " + (T + 6) + ")");
      hover.setAttribute("visibility", "visible");
    }

    var start = null;
    svg.addEventListener("pointerdown", function (e) {
      var p = local(e);
      if (!p || e.button !== 0 || p.x < L || p.x > L + W || p.y < T || p.y > T + H) { return; }
      start = p.x;
      svg.setPointerCapture(e.pointerId);
    });
    svg.addEventListener("pointermove", function (e) {
      var p = local(e);
      if (!p) { return; }
      if (start === null) {
        if (p.y >= T && p.y <= T + H) { point(p.x); } else { hover.setAttribute("visibility", "hidden"); }
        return;
      }
      var x = Math.min(Math.max(p.x, L), L + W);
      brush.setAttribute("x", Math.min(start, x));
      brush.setAttribute("width", Math.abs(x - start));
      brush.setAttribute("visibility", Math.abs(x - start) > DRAG_PX ? "visible" : "hidden");
      point(p.x);
    });
    svg.addEventListener("pointerup", function (e) {
      if (start === null) { return; }
      var p = local(e);
      var end = p ? Math.min(Math.max(p.x, L), L + W) : start;
      brush.setAttribute("visibility", "hidden");
      if (Math.abs(end - start) > DRAG_PX) {
        show(indexAt(Math.min(start, end)), indexAt(Math.max(start, end)));
      } else {
        point(end);
      }
      start = null;
    });
    svg.addEventListener("pointercancel", function () {
      start = null;
      brush.setAttribute("visibility", "hidden");
    });
    svg.addEventListener("pointerleave", function () {
      if (start === null) { hover.setAttribute("visibility", "hidden"); }
    });
    svg.addEventListener("dblclick", function () { show(x0, x1); });
    svg.addEventListener("wheel", function (e) {
      var p = local(e);
      if (!p || p.x < L || p.x > L + W) { return; }
      if (e.ctrlKey || e.metaKey) {
        e.preventDefault();
        zoomAbout(indexAt(p.x), Math.exp(e.deltaY * 0.002));
      } else if (!full() && (e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY))) {
        e.preventDefault();
        pan((e.deltaX || e.deltaY) / W * (b - a));
      }
    }, {passive: false});
    draw();
  }

  function init() {
    Array.prototype.forEach.call(document.querySelectorAll("figure[data-equity]"), setup);
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
