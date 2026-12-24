/* director.js: camera rig, parallax depth, beat clock and captions for HyperFrames compositions.
 * Part of the shorts kit (MIT). Needs GSAP (vendor/gsap.min.js) loaded first.
 *
 * Inputs (plain scripts loaded before this file):
 *   window.TIMING  from timing.js (scripts/voice.py): { duration, beats: [{ n, start, end, vo, stress, words: [{ w, start, end }] }] }
 *   window.ART     from art.js (scripts/art.py):      { motion: { ease: {...}, dur: {...} }, colors: {...} }
 *
 * World model: #camera holds full-frame .layer elements, each with data-depth (far 0.35, mid 0.7, stage 1, near 1.4).
 * The camera is a point (x, y) in world pixels that sits at the frame centre, a zoom z and a roll r (degrees).
 * Each layer moves by its depth, which is what makes foreground and background separate (parallax).
 * Everything is a tween on one paused GSAP timeline, so HyperFrames can seek any frame deterministically.
 * pop/show hide an element before its FIRST entrance. If it is already on screen at frame 0, declare that first:
 *   S.set("#el", { autoAlpha: 1 }, 0)
 * Declare camera moves in time order: relative helpers (pan, drift, kick, lookAt without z) build on the previous move.
 */
(function () {
  "use strict";
  var W = 1080, H = 1920, CX = W / 2, CY = H / 2;

  function create(opts) {
    opts = opts || {};
    var timing = opts.timing || window.TIMING;
    var art = opts.art || window.ART || {};
    if (!timing || !timing.beats || !timing.beats.length) throw new Error("director: window.TIMING missing (run scripts/voice.py)");
    var motion = art.motion || {};
    var EASE = Object.assign({ move: "power3.inOut", enter: "back.out(1.5)", exit: "power2.in", settle: "power2.out", camera: "power3.inOut" }, motion.ease || {});
    var DUR = Object.assign({ fast: 0.3, base: 0.55, slow: 1.0, camera: 1.3 }, motion.dur || {});
    var compId = opts.compositionId || "main";
    var tl = gsap.timeline({ paused: true });
    var cam = { x: CX, y: CY, z: 1, r: 0 };
    var plan = { x: CX, y: CY, z: 1, r: 0 }; // camera state as planned so far (build time), for relative moves
    var layers = [];
    var ledger = [];
    var beats = timing.beats;

    // ---- clock -------------------------------------------------------------------------------
    function beat(n) {
      for (var i = 0; i < beats.length; i++) if (beats[i].n === n) return beats[i];
      throw new Error("director: no beat " + n);
    }
    /** Absolute time of beat n plus offset (s). Negative offsets anticipate the line. */
    function t(n, offset) { return Math.max(0, beat(n).start + (offset || 0)); }
    function end(n, offset) { return beat(n).end + (offset || 0); }
    /** Time a word is spoken in beat n (first match, case- and punctuation-insensitive). Falls back to beat start. */
    function w(n, word, offset) {
      var b = beat(n), key = norm(word);
      for (var i = 0; i < (b.words || []).length; i++) if (norm(b.words[i].w) === key) return b.words[i].start + (offset || 0);
      console.warn("director: word '" + word + "' not in beat " + n + "; using beat start");
      return b.start + (offset || 0);
    }
    /** Time of the beat's stress word (storyboard `stress`), else its start. */
    function stress(n, offset) { var b = beat(n); return b.stress ? w(n, b.stress, offset) : t(n, offset); }
    function norm(s) { return String(s).toLowerCase().replace(/[^a-z0-9%]+/g, ""); }
    function log(kind, target, at, dur) { ledger.push({ kind: kind, target: String(target), at: +at.toFixed(3), dur: +(dur || 0).toFixed(3) }); }

    // ---- camera rig --------------------------------------------------------------------------
    function rig(sel) {
      var root = typeof sel === "string" ? document.querySelector(sel) : sel;
      if (!root) throw new Error("director: camera root " + sel + " not found");
      root.querySelectorAll(".layer").forEach(function (el) {
        var d = parseFloat(el.getAttribute("data-depth"));
        el.style.transformOrigin = "0 0";
        layers.push({ el: el, d: isNaN(d) ? 1 : d });
      });
      apply();
      return api;
    }
    function apply() {
      for (var i = 0; i < layers.length; i++) {
        var L = layers[i], d = L.d;
        var zl = 1 + (cam.z - 1) * d;
        var fx = CX + (cam.x - CX) * d, fy = CY + (cam.y - CY) * d;
        L.el.style.transform = "translate(" + CX + "px," + CY + "px) scale(" + zl + ") rotate(" + cam.r * d + "deg) translate(" + -fx + "px," + -fy + "px)";
      }
    }
    /** World-space centre of an element, measured with the camera at rest. */
    var rest = {};
    function centre(sel) {
      if (rest[sel]) return rest[sel];
      var el = document.querySelector(sel);
      if (!el) throw new Error("director: " + sel + " not found");
      var layerEl = el.closest(".layer");
      var saved = layerEl ? layerEl.style.transform : "";
      if (layerEl) layerEl.style.transform = "none";
      var frame = document.querySelector("[data-composition-id]") || document.body;
      var fr = frame.getBoundingClientRect(), r = el.getBoundingClientRect();
      var k = W / fr.width;
      var d = layerEl ? parseFloat(layerEl.getAttribute("data-depth")) || 1 : 1;
      if (layerEl) layerEl.style.transform = saved;
      rest[sel] = { x: (r.left - fr.left + r.width / 2) * k, y: (r.top - fr.top + r.height / 2) * k, w: r.width * k, h: r.height * k, d: d };
      return rest[sel];
    }
    /** Move the camera. to: { x, y, z, r } (any subset). */
    function move(to, at, dur, ease) {
      dur = dur == null ? DUR.camera : dur;
      Object.keys(to).forEach(function (k) { if (typeof to[k] === "number") plan[k] = to[k]; });
      tl.to(cam, Object.assign({}, to, { duration: dur, ease: ease || EASE.camera, onUpdate: apply }), at);
      log("camera", JSON.stringify(to), at, dur);
      return api;
    }
    /** Frame an element: centre it and zoom so it fills `fill` (0-1) of the frame height or width. */
    function lookAt(sel, at, o) {
      o = o || {};
      var c = centre(sel), d = c.d;
      var z = o.z;
      if (z == null && o.fill) z = Math.min((W * o.fill) / c.w, (H * o.fill) / c.h);
      if (z == null) z = 1 + (plan.z - 1) * d; // keep the element's current apparent size
      // a point in a layer of depth d lands on the frame centre when cam.x = CX + (p.x - CX) / d
      var to = { x: CX + (c.x - CX) / d, y: CY + (c.y - CY) / d, z: 1 + (z - 1) / d };
      if (o.r != null) to.r = o.r;
      if (o.dx) to.x += o.dx; if (o.dy) to.y += o.dy;
      return move(to, at, o.dur, o.ease);
    }
    /** Push in (or pull out with z < current) without changing the framing point. */
    function push(z, at, dur, ease) { return move({ z: z }, at, dur, ease); }
    /** Pan by dx, dy world pixels from the planned framing point. */
    function pan(dx, dy, at, dur, ease) { return move({ x: plan.x + (dx || 0), y: plan.y + (dy || 0) }, at, dur, ease); }
    /** Slow continuous push used during holds: keeps the parallax alive without idle wobble. */
    function drift(at, dur, dz) { return move({ z: plan.z * (1 + (dz || 0.03)) }, at, dur, "sine.inOut"); }
    /** Zoom-through: dive into an element until it fills the frame, then swap scenes on the last frames. */
    function zoomThrough(sel, at, o) {
      o = o || {};
      var dur = o.dur || DUR.camera;
      lookAt(sel, at, { z: o.z || 9, dur: dur, ease: o.ease || "power3.in" });
      if (o.hide) hide(o.hide, at + dur - 0.02);
      if (o.show) show(o.show, at + dur - 0.02);
      if (o.reset) cut(o.reset, at + dur);
      log("zoomThrough", sel, at, dur);
      return api;
    }
    /** Jump the camera instantly (used right after a cut). */
    function cut(to, at) { Object.keys(to).forEach(function (k) { plan[k] = to[k]; }); tl.set(cam, Object.assign({}, to, { onUpdate: apply }), at); log("cut", JSON.stringify(to), at); return api; }

    // ---- element helpers (all logged, all on the one timeline) --------------------------------
    var seen = {};
    /** First appearance of an element: hide it from frame 0 so it doesn't flash before its entrance. */
    function parts(sel) { return typeof sel === "string" ? sel.split(",").map(function (x) { return x.trim(); }) : []; }
    function mark(sel) { parts(sel).forEach(function (x) { seen[x] = true; }); }
    function firstAppearance(sel, at) {
      var fresh = parts(sel).filter(function (x) { return !seen[x]; });
      mark(sel);
      if (at > 0 && fresh.length) tl.set(fresh.join(", "), { autoAlpha: 0 }, 0);
    }
    function show(sel, at, dur) {
      firstAppearance(sel, at);
      if (dur) tl.fromTo(sel, { autoAlpha: 0 }, { autoAlpha: 1, duration: dur, ease: EASE.settle, immediateRender: false }, at);
      else tl.set(sel, { autoAlpha: 1 }, at);
      log("show", sel, at, dur); return api;
    }
    function hide(sel, at, dur) {
      mark(sel);
      if (dur) tl.to(sel, { autoAlpha: 0, duration: dur, ease: EASE.exit }, at);
      else tl.set(sel, { autoAlpha: 0 }, at);
      log("hide", sel, at, dur); return api;
    }
    /** Pop in with overshoot (anticipation + settle). from: extra start props, e.g. { y: 40 }. */
    function pop(sel, at, o) {
      o = o || {};
      firstAppearance(sel, at);
      tl.fromTo(sel, Object.assign({ autoAlpha: 0, scale: o.from || 0.6, transformOrigin: o.origin || "50% 50%" }, o.fromVars || {}),
        { autoAlpha: 1, scale: 1, x: 0, y: 0, rotation: 0, duration: o.dur || DUR.base, ease: o.ease || EASE.enter, stagger: o.stagger || 0, immediateRender: false }, at);
      log("pop", sel, at, o.dur || DUR.base); return api;
    }
    /** Tween any properties (state change). */
    function to(sel, vars, at, dur, ease) {
      tl.to(sel, Object.assign({ duration: dur == null ? DUR.base : dur, ease: ease || EASE.move }, vars), at);
      log("to", sel, at, dur == null ? DUR.base : dur); return api;
    }
    function set(sel, vars, at) { if (at <= 0) mark(sel); tl.set(sel, vars, at); log("set", sel, at); return api; }
    /** Draw an SVG stroke on (path, line, circle, polyline). */
    function draw(sel, at, dur, ease) {
      document.querySelectorAll(sel).forEach(function (p) {
        var len = p.getTotalLength ? p.getTotalLength() : 1000;
        p.style.strokeDasharray = len + " " + len;
        tl.set(p, { strokeDashoffset: len }, 0);
        tl.fromTo(p, { strokeDashoffset: len }, { strokeDashoffset: 0, duration: dur || DUR.slow, ease: ease || EASE.move, immediateRender: false }, at);
      });
      log("draw", sel, at, dur || DUR.slow); return api;
    }
    /** Count a number up or down inside an element. fmt: function(n) -> string. */
    function count(sel, from, toV, at, dur, fmt) {
      var el = document.querySelector(sel), o = { v: from };
      fmt = fmt || function (n) { return String(Math.round(n)); };
      el.textContent = fmt(from);
      tl.to(o, { v: toV, duration: dur || DUR.slow, ease: EASE.settle, onUpdate: function () { el.textContent = fmt(o.v); } }, at);
      log("count", sel, at, dur || DUR.slow); return api;
    }
    /** Small camera kick on an impact (one shot, decays; not idle shake). */
    function kick(at, amount) {
      var a = amount || 6, x = plan.x, y = plan.y;
      tl.to(cam, { keyframes: [{ x: x + a, y: y - a * 0.6, duration: 0.05 }, { x: x - a, y: y + a * 0.4, duration: 0.07 }, { x: x, y: y, duration: 0.12 }], ease: "power1.out", onUpdate: apply }, at);
      log("kick", "camera", at, 0.24); return api;
    }

    // ---- captions ----------------------------------------------------------------------------
    /** Word-synced captions: chunks of <= maxWords, active word in accent colour. */
    function captions(sel, o) {
      o = o || {};
      var max = o.maxWords || 3, box = document.querySelector(sel);
      if (!box) throw new Error("director: caption box " + sel + " not found");
      box.setAttribute("data-track-kind", "captions"); // HyperFrames: captions track (read with the voice, exempt from line_unread)
      var words = [];
      beats.forEach(function (b) { (b.words || []).forEach(function (x) { words.push(x); }); });
      var chunks = [], cur = [];
      words.forEach(function (x, i) {
        cur.push(x);
        var brk = /[.,!?;:]$/.test(x.w) || cur.length >= max || (words[i + 1] && words[i + 1].start - x.end >= 0.15);
        if (brk) { chunks.push(cur); cur = []; }
      });
      if (cur.length) chunks.push(cur);
      var starts = chunks.map(function (c) { return Math.max(0.1, c[0].start - 0.05); });
      chunks.forEach(function (c, i) {
        var div = document.createElement("div");
        div.className = "cap-chunk";
        c.forEach(function (x) { var s = document.createElement("span"); s.className = "cap-word"; s.textContent = x.w.replace(/[,;:]$/, "") + " "; div.appendChild(s); x._el = s; });
        box.appendChild(div);
        var start = starts[i];
        var stop = i + 1 < chunks.length ? Math.min(starts[i + 1], c[c.length - 1].end + 0.6) : c[c.length - 1].end + 0.4;
        tl.set(div, { autoAlpha: 0, xPercent: -50 }, 0);
        tl.fromTo(div, { autoAlpha: 0, xPercent: -50, y: 14, scale: 0.96 }, { autoAlpha: 1, xPercent: -50, y: 0, scale: 1, duration: 0.12, ease: "power2.out", immediateRender: false }, start);
        tl.to(div, { autoAlpha: 0, duration: 0.06, ease: "power2.in" }, stop - 0.06);
        tl.set(div, { autoAlpha: 0 }, stop);
        c.forEach(function (x) { tl.set(x._el, { className: "cap-word on" }, x.start); });
      });
      log("captions", sel, 0, 0); return api;
    }

    // ---- finish ------------------------------------------------------------------------------
    /** Register the timeline with HyperFrames and expose the ledger for gates and the critic. */
    function done() {
      tl.set({}, {}, timing.duration); // make the timeline exactly as long as the voice track
      window.__timelines = window.__timelines || {};
      window.__timelines[compId] = tl;
      window.__director = { ledger: ledger, beats: beats.map(function (b) { return { n: b.n, start: b.start, end: b.end }; }) };
      tl.seek(0);
      return tl;
    }

    var api = { tl: tl, cam: cam, EASE: EASE, DUR: DUR, beat: beat, t: t, end: end, w: w, stress: stress,
      rig: rig, move: move, lookAt: lookAt, push: push, pan: pan, drift: drift, zoomThrough: zoomThrough, cut: cut,
      show: show, hide: hide, pop: pop, to: to, set: set, draw: draw, count: count, kick: kick,
      captions: captions, centre: centre, done: done };
    return api;
  }

  window.Director = { create: create, W: W, H: H };
})();
