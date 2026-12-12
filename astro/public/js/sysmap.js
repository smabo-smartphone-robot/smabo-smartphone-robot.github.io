/* sysmap.js — interactive system-architecture diagram.
 *
 * Each page specifies active flows + labels via data-flows (JSON array).
 * Only those flows are highlighted; others are dimmed with no label.
 * Transport colours: ws=blue, webrtc=amber, rest=green  (matches drawio reference).
 *
 * Embed:
 *   <svg class="sys-svg" viewBox="0 0 1200 520"
 *        data-flows='[{"from":"app","to":"web","transport":"webrtc","lines":["画像"]}]'>
 *   </svg>
 *
 * data-flows keys: from/to = node id (app|esp32|web|ros), transport = ws|webrtc|rest
 *
 * smabo-app runs the server: smabo-web, smabo-esp32 and smabo-ros all connect
 * to it. smabo-ros is optional: an extension of smabo (navigation, motion
 * planning) on a PC, drawn in its own frame. Settings (REST) for the
 * ESP32 go through smabo-app: smabo-web sends them to the server's
 * /devices/esp32/…, which passes them on. So a page's
 *   {"from":"web","to":"esp32","transport":"rest", ...}
 * is drawn as web → app → esp32, with the label on both legs. smabo-web's
 * Navigation / Motion Plan tabs talk to smabo-ros's rosbridge directly
 * (web ⇄ ros).
 */
(function () {
  "use strict";
  var SVGNS = "http://www.w3.org/2000/svg";

  /* ---- layout (viewBox 0 0 1000 572, set in build) ----------------------- */
  var CONTAINERS = [
    { label: "外部ツール", labelEn: "External tools", members: ["web"],
      x: 20, y: 16,  w: 460, h: 184 },
    /* smabo-ros adds features to smabo (navigation, motion planning), so its
       frame grows out of the smabo body's top edge: one outline, the
       extension a lighter tab above a dashed seam (drawn with the body) */
    { label: "機能拡張", labelEn: "Extensions", members: ["ros"],
      x: 620, y: 16, w: 360, h: 224, tabOfBody: true },
    { label: "smabo本体",  labelEn: "smabo body", members: ["app", "esp32", "ros"],
      x: 20, y: 240, w: 960, h: 282, lblBottom: true },
  ];

  var NODES = [
    { id: "web",   icon: "🖥️", label: "smabo-web",   sub: "ブラウザ",       subEn: "Browser",
      role: "smaboへの制御指示、センサ値の可視化", roleEn: "Commands to smabo, sensor visualization",
      x: 40,  y: 60,  w: 420, h: 120 },
    { id: "ros",   icon: "🤖", label: "smabo-ros",   sub: "PC/SBC",         subEn: "PC/SBC",
      role: "機能拡張（ナビゲーション、動作計画）", roleEn: "Extensions (navigation, motion planning)",
      x: 640, y: 60,  w: 320, h: 120 },
    { id: "app",   icon: "📱", label: "smabo-app",   sub: "スマートフォン", subEn: "Smartphone",
      role: ["smaboの顔、スマホセンサ値の送信、", "画像処理・音声処理、サーバー（通信の中継）"], roleEn: ["smabo's face, phone sensor data,", "image & audio processing, server (relay)"],
      x: 40,  y: 356, w: 420, h: 120 },
    { id: "esp32", icon: "🔌", label: "smabo-esp32", sub: "ESP32",          subEn: "ESP32",
      role: "アクチュエータの制御、センサ値の送信", roleEn: "Actuator control, sensor data",
      x: 640, y: 356, w: 320, h: 120 },
  ];

  /* Geometry only — labels come from data-flows at runtime.
   *   horizontal: label = [x, lineY, anchor]      one line just above the arrow;
   *               fit = [maxWidth, "up"|"down"]   if that line is wider, one
   *               item per line, stacked above ("up") or below ("down")
   *   vertical:   label = [x, refY, anchor, "top"|"bottom"|"middle", maxWidth]
   *               a stack of lines, wrapped to maxWidth; "middle" centres the
   *               stack on (x, refY) — on the arrow itself, over a white halo.
   * smabo-ros ⇄ smabo-app are elbows (app top → up → right → ros bottom),
   * laid out as a staircase so they never cross: the one leaving app
   * furthest right turns lowest and reaches ros furthest right. Their labels
   * sit on the horizontal leg, left-aligned at x 470, where no vertical
   * line passes.                                                        */
  var FLOWS = [
    /* smabo-web ⇄ smabo-app (x 70 / 150 / 230 / 310) */
    { from: "web",   to: "app",   transport: "ws",
      pts: [[70, 180], [70, 356]],   label: [70, 268, "middle", "middle", 76] },

    { from: "web",   to: "app",   transport: "rest",
      pts: [[150, 180], [150, 356]], label: [150, 268, "middle", "middle", 76] },

    { from: "app",   to: "web",   transport: "webrtc",
      pts: [[230, 356], [230, 180]], label: [230, 268, "middle", "middle", 76] },

    { from: "app",   to: "web",   transport: "ws",
      pts: [[310, 356], [310, 180]], label: [310, 268, "middle", "middle", 76] },

    /* smabo-app ⇄ smabo-esp32 (y 388 / 416 / 444) */
    { from: "app",   to: "esp32", transport: "ws",
      pts: [[460, 388], [640, 388]], label: [466, 388, "start"] },

    { from: "app",   to: "esp32", transport: "rest",
      pts: [[460, 416], [640, 416]], label: [466, 416, "start"] },

    { from: "esp32", to: "app",   transport: "ws",
      pts: [[640, 444], [460, 444]], label: [634, 444, "end"] },

    /* smabo-web ⇄ smabo-ros (rosbridge; y 104 / 140) */
    { from: "web",   to: "ros",   transport: "ws",
      pts: [[460, 104], [640, 104]], label: [486, 104, "start"], fit: [128, "up"] },

    { from: "ros",   to: "web",   transport: "ws",
      pts: [[640, 140], [460, 140]], label: [614, 140, "end"],   fit: [128, "down"] },

    /* smabo-ros ⇄ smabo-app (elbows; app x 380 / 410 / 440 turn at
       y 264 / 288 / 312 — inside the body frame, which the extension
       tab joins — and reach ros at x 700 / 730 / 760) */
    { from: "app",   to: "ros",   transport: "webrtc",
      pts: [[380, 356], [380, 264], [700, 264], [700, 180]], label: [470, 264, "start"] },

    { from: "app",   to: "ros",   transport: "ws",
      pts: [[410, 356], [410, 288], [730, 288], [730, 180]], label: [470, 288, "start"] },

    { from: "ros",   to: "app",   transport: "ws",
      pts: [[760, 180], [760, 312], [440, 312], [440, 356]], label: [470, 312, "start"] },
  ];

  /* A flow drawn as several legs: [from, to, transport]; every leg is labelled. */
  var ROUTES = {
    "web>esp32>rest": [["web", "app", "rest"], ["app", "esp32", "rest"]],
  };

/* data-flows entries → one entry per drawn leg (same leg twice: lines merged). */
  function expandFlows(specs) {
    var out = [];
    function add(from, to, transport, lines) {
      for (var i = 0; i < out.length; i++) {
        var o = out[i];
        if (o.from === from && o.to === to && o.transport === transport) {
          (lines || []).forEach(function (s) { if (o.lines.indexOf(s) < 0) o.lines.push(s); });
          return;
        }
      }
      out.push({ from: from, to: to, transport: transport, lines: (lines || []).slice() });
    }
    specs.forEach(function (af) {
      var legs = ROUTES[af.from + ">" + af.to + ">" + af.transport];
      if (!legs) { add(af.from, af.to, af.transport, af.lines); return; }
      legs.forEach(function (l) { add(l[0], l[1], l[2], af.lines); });
    });
    return out;
  }

  /* ---- SVG helpers ------------------------------------------------------- */
  function el(tag, attrs) {
    var e = document.createElementNS(SVGNS, tag);
    if (attrs) for (var k in attrs) if (Object.prototype.hasOwnProperty.call(attrs, k)) e.setAttribute(k, attrs[k]);
    return e;
  }
  function text(x, y, str, cls, anchor) {
    var t = el("text", { x: x, y: y, class: cls });
    if (anchor) t.setAttribute("text-anchor", anchor);
    t.textContent = str;
    return t;
  }
  function arrowMarker(id, cls) {
    var mk = el("marker", { id: id, viewBox: "0 0 10 10", refX: 9, refY: 5,
      markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" });
    mk.appendChild(el("path", { d: "M 0 0 L 10 5 L 0 10 z", class: cls }));
    return mk;
  }

  /* ---- main build -------------------------------------------------------- */
  function build(svg) {
    var isEn = window.location.pathname.indexOf('/en/') !== -1;
    var variant = svg.getAttribute("data-variant") || "";
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    if (variant === "ros-detail") { rosDetail(svg, isEn); return; }
    /* the diagram spans x 20–980; the legend sits under it (y 552), so the
     * pages' viewBox="0 0 1200 520" is replaced and the diagram draws larger */
    svg.setAttribute("viewBox", "0 0 1000 572");

    /* parse data-flows */
    var activeFlows = [];
    try { activeFlows = JSON.parse(svg.getAttribute("data-flows") || "[]"); } catch(e) {}
    if (!Array.isArray(activeFlows)) activeFlows = [];
    activeFlows = expandFlows(activeFlows);

    /* parse data-active (comma-separated node IDs for node-only highlight) */
    var hi = {};
    (svg.getAttribute("data-active") || "").split(",").forEach(function (s) {
      s = s.trim(); if (s) hi[s] = true;
    });

    /* highlighted nodes = data-active + endpoints of all active flows */
    activeFlows.forEach(function (af) { hi[af.from] = true; hi[af.to] = true; });

    var anyActive = activeFlows.length > 0 || Object.keys(hi).length > 0;

    /* match FLOWS geometry entries against active flow specs */
    FLOWS.forEach(function (f) {
      var match = null;
      for (var i = 0; i < activeFlows.length; i++) {
        var af = activeFlows[i];
        if (af.from === f.from && af.to === f.to && af.transport === f.transport) {
          match = af; break;
        }
      }
      f._on    = !!match;
      f._lines = match && match.lines.length ? match.lines : null;
    });

    /* defs: arrow markers */
    var defs = el("defs");
    defs.appendChild(arrowMarker("sys-arrow-dim",    "sys-arrow sys-arrow--dim"));
    defs.appendChild(arrowMarker("sys-arrow-ws",     "sys-arrow sys-arrow--ws"));
    defs.appendChild(arrowMarker("sys-arrow-webrtc", "sys-arrow sys-arrow--webrtc"));
    defs.appendChild(arrowMarker("sys-arrow-rest",   "sys-arrow sys-arrow--rest"));
    svg.appendChild(defs);

    /* containers */
    var gC = el("g");
    var tab = CONTAINERS.filter(function (c) { return c.tabOfBody; })[0];
    CONTAINERS.forEach(function (c) {
      if (c.tabOfBody) return;
      var on = c.members.some(function (m) { return hi[m]; });
      var g = el("g", { class: "sys-cont" + (on ? " is-active" : "") });
      if (c.lblBottom && tab) bodyWithTab(g, c, tab, isEn);
      else g.appendChild(el("rect", { class: "sys-container " + (c.lblBottom ? "sys-container--body" : "sys-container--ext"),
        x: c.x, y: c.y, width: c.w, height: c.h, rx: 20, ry: 20 }));
      var lx = c.x + c.w / 2;
      var ly = c.lblBottom ? c.y + c.h - 14 : c.y + 24;
      var clabel = isEn && c.labelEn ? c.labelEn : c.label;
      g.appendChild(text(lx, ly, clabel, "sys-container__label" + (c.lblBottom ? " sys-container__label--body" : ""), "middle"));
      gC.appendChild(g);
    });
    svg.appendChild(gC);

    /* edges (all lines first, then the labels, so no line crosses a label) */
    var gE = el("g"), gL = el("g");
    FLOWS.forEach(function (f) {
      var d = "M " + f.pts.map(function (p) { return p[0] + " " + p[1]; }).join(" L ");
      var mkId = f._on ? ("sys-arrow-" + f.transport) : "sys-arrow-dim";
      gE.appendChild(el("path", {
        class: "sys-edge sys-edge--" + f.transport + (f._on ? " is-flow" : ""),
        d: d, fill: "none", "marker-end": "url(#" + mkId + ")" }));
      if (f._on && f._lines) gL.appendChild(flowLabel(f));
    });
    svg.appendChild(gE);

    /* nodes */
    var gN = el("g");
    NODES.forEach(function (n) {
      var on = hi[n.id], cx = n.x + n.w / 2, cy = n.y + n.h / 2;
      var g = el("g", { class: "sys-node" + (anyActive ? (on ? " is-active" : " is-dim") : "") });
      g.appendChild(el("rect", { class: "sys-node__box", x: n.x, y: n.y, width: n.w, height: n.h, rx: 14, ry: 14 }));
      {
        /* role: one line, or several (an array) when it is long */
        var role = [].concat(isEn && n.roleEn ? n.roleEn : n.role), top = cy - 18 - (role.length - 1) * 9;
        g.appendChild(text(cx, top, n.icon + "  " + n.label, "sys-node__label", "middle"));
        g.appendChild(text(cx, top + 23, (isEn && n.subEn ? n.subEn : n.sub), "sys-node__sub", "middle"));
        role.forEach(function (r, i) { g.appendChild(text(cx, top + 46 + i * 18, r, "sys-node__role", "middle")); });
      }
      gN.appendChild(g);
    });
    svg.appendChild(gN);
    svg.appendChild(gL);

    svg.appendChild(legend(isEn));
  }

  /* ---- data-variant="ros-detail": inside smabo-ros (viewBox 0 0 1200 540) ----
   * The big picture: what comes from smabo (app, esp32, web) over WebSocket /
   * WebRTC is converted to ROS 2, and the ROS 2 nodes (odometry, …) and the
   * tools (Nav2 / MoveIt2) talk to it and to each other over ROS 2.         */
  function rosDetail(svg, isEn) {
    var J = !isEn;
    var defs = el("defs");
    ["ws", "webrtc", "ros"].forEach(function (k) {
      defs.appendChild(arrowMarker("sys-arrow-" + k, "sys-arrow sys-arrow--" + k));
    });
    svg.appendChild(defs);

    function box(x, y, w, h, title, sub, cls) {
      var g = el("g", { class: "sys-node" + (cls ? " " + cls : "") });
      g.appendChild(el("rect", { class: "sys-node__box", x: x, y: y, width: w, height: h, rx: 12, ry: 12 }));
      g.appendChild(text(x + w / 2, y + h / 2 - (sub ? 4 : -5), title, "sys-dt__title", "middle"));
      if (sub) g.appendChild(text(x + w / 2, y + h / 2 + 16, sub, "sys-node__sub", "middle"));
      svg.appendChild(g);
    }
    function group(x, y, w, h, label, cls, note) {
      svg.appendChild(el("rect", { class: "sys-dt__group " + (cls || ""), x: x, y: y, width: w, height: h, rx: 14, ry: 14 }));
      if (label) svg.appendChild(text(x + 14, y + 22, label, "sys-dt__group-label", "start"));
      if (note)  svg.appendChild(text(x + 14, y + 40, note,  "sys-dt__group-note",  "start"));
    }
    function vlink(x, y1, y2, kind, label, labelY) {
      svg.appendChild(el("path", { class: "sys-dt__link sys-dt__link--" + kind, d: "M " + x + " " + y1 + " L " + x + " " + y2,
        "marker-start": "url(#sys-arrow-" + kind + ")", "marker-end": "url(#sys-arrow-" + kind + ")" }));
      if (!label) return;
      var mid = labelY || (y1 + y2) / 2, rows = [].concat(label);
      var g = el("g", { class: "sys-flabel sys-flabel--" + kind + " is-on" + (mid >= 150 ? " sys-flabel--in" : "") });
      var top = mid + 4.5 - (rows.length - 1) * LINE_H / 2;
      rows.forEach(function (r, i) { g.appendChild(text(x + 10, top + i * LINE_H, r, "sys-flabel__item", "start")); });
      svg.appendChild(g);
    }
    var vals = J ? ["センサ値", "制御値"] : ["Sensor values", "Control values"];
    var img  = J ? "画像" : "Camera feed";

    /* top: smabo itself and the browser, in one frame */
    group(40, 16, 1120, 84, null, "sys-dt__group--ext");
    box(60,  32, 400, 52, "📱 smabo-app", null);
    box(480, 32, 280, 52, "🔌 smabo-esp32", null);
    box(780, 32, 360, 52, "🖥️ smabo-web", null);

    /* the smabo-ros frame */
    svg.appendChild(el("rect", { class: "sys-dt__frame", x: 24, y: 150, width: 1152, height: 346, rx: 18, ry: 18 }));
    svg.appendChild(text(44, 182, "🤖  smabo-ros", "sys-node__label sys-dt__frame-label", "start"));
    svg.appendChild(text(1158, 182, "PC", "sys-node__sub", "end"));

    /* everything that comes in is converted, then it is ROS 2 */
    vlink(300, 100, 200, "ws", vals, 125);
    vlink(480, 100, 200, "webrtc", img, 125);
    vlink(960, 100, 200, "ws", J ? "地図・目標など" : "Map, goal, …", 125);
    box(40, 200, 1120, 44, J ? "変換（WebSocket・WebRTC ⇄ ROS 2）" : "Conversion (WebSocket / WebRTC ⇄ ROS 2)", null, "sys-dt__conv");
    vlink(280, 244, 296, "ros");
    vlink(940, 244, 296, "ros");

    /* the nodes this repository adds (smabo_ros), with their names */
    group(40, 296, 520, 184, J ? "ROS2ノード" : "ROS 2 nodes", "sys-dt__group--nodes");
    [[J ? "オドメトリの配信" : "Odometry (ROS time)", "odom_node"],
     [J ? "カメラ映像の受信" : "Camera feed", "webrtc_camera_node"],
     [J ? "ロボットモデルの配信" : "Robot model", "robot_model_server"],
     [J ? "サーボ指令の変換" : "Servo commands", "servo_trajectory_bridge"],
     [J ? "モードの切り替え" : "Mode switching", "mode_manager"]
    ].forEach(function (n, i) {
      box(56 + (i % 3) * 168, 336 + Math.floor(i / 3) * 70, 160, 62, n[0], n[1], "sys-dt__calc");
    });
    group(720, 296, 440, 184, J ? "ROS 2 のツール" : "ROS 2 tools", "sys-dt__group--tools");
    box(740, 336, 190, 128, "Nav2",    J ? "ナビゲーション" : "Navigation");
    box(950, 336, 190, 128, "MoveIt2", J ? "動作計画" : "Motion plan");

    /* nodes <-> tools: ROS 2 communication */
    svg.appendChild(el("path", { class: "sys-dt__link sys-dt__link--ros", d: "M 560 400 L 720 400",
      "marker-start": "url(#sys-arrow-ros)", "marker-end": "url(#sys-arrow-ros)" }));
    var rl = el("g", { class: "sys-flabel sys-flabel--ros is-on sys-flabel--in" });
    rl.appendChild(text(640, 386, J ? "ROS 2 通信" : "ROS 2", "sys-flabel__item", "middle"));
    svg.appendChild(rl);

    var g = el("g", { class: "sys-legend" });
    [["ws", "WebSocket"], ["webrtc", "WebRTC"], ["ros", J ? "ROS 2 通信" : "ROS 2 communication"]].forEach(function (row, i) {
      var lx = 40 + i * 200, ly = 520;
      g.appendChild(el("line", { class: "sys-legend__line sys-legend__line--" + row[0], x1: lx, y1: ly, x2: lx + 32, y2: ly }));
      g.appendChild(text(lx + 42, ly + 4, row[1], "sys-legend__label", "start"));
    });
    svg.appendChild(g);
  }

  /* ---- label on active arrow -------------------------------------------- */
  var LINE_H = 17;

  /* Rough width of 13px bold text: CJK ≈ 1em, latin ≈ 0.58em. */
  function textWidth(str) {
    var w = 0;
    for (var i = 0; i < str.length; i++) {
      var c = str.charCodeAt(i);
      if (c !== 0x200b) w += c > 0x2e80 ? 13 : 7.6;   /* a zero-width space has no width */
    }
    return w;
  }

  /* Break one item into lines no wider than maxW, at spaces or between
   * CJK characters (a latin word such as "esp32" is never split). Some
   * breaks are preferred: after a space, "の", "・", "、" or a zero-width
   * space (U+200B, a hint written in data-flows), and between a latin word
   * and CJK text. So "手動の速度指令" becomes "手動の / 速度指令" and
   * "esp32設定変更" becomes "esp32 / 設定変更", not "…変 / 更".          */
  var SOFT_BREAK = /^(\s+|の|・|、|\u200b)$/;
  var LATIN = /^[\x21-\x7e]+$/;
  function wrap(str, maxW) {
    if (textWidth(str.replace(/\u200b/g, "")) <= maxW) return [str.replace(/\u200b/g, "")];
    var tokens = str.match(/[\x21-\x7e]+|\s+|[^\x00-\x7f]/g) || [str];
    var out = [];
    while (tokens.length) {
      /* the most tokens that fit (at least one) */
      var n = 1;
      while (n < tokens.length && textWidth(tokens.slice(0, n + 1).join("").trim()) <= maxW) n++;
      if (n < tokens.length) {
        /* step back to the last soft break inside the line, if any */
        for (var k = n; k > 0; k--) {
          if (SOFT_BREAK.test(tokens[k - 1]) ||
              LATIN.test(tokens[k - 1]) !== LATIN.test(tokens[k])) { n = k; break; }
        }
      }
      var line = tokens.slice(0, n).join("").replace(/\u200b/g, "").trim();
      if (line) out.push(line);
      tokens = tokens.slice(n);
    }
    return out;
  }

  /* The body frame with the extension tab on its top edge (tab.x … right
     edge, tab.y … body top): one outline, a square corner where they meet,
     the tab lightened and split off by a dashed seam, its label at the top. */
  function bodyWithTab(g, c, t, isEn) {
    var r = 20, L = c.x, R = c.x + c.w, T = c.y, B = c.y + c.h, tx = t.x, ty = t.y;
    var arc = function (x, y, sweep) { return " A " + r + " " + r + " 0 0 " + sweep + " " + x + " " + y; };
    var d = "M " + L + " " + (T + r) + arc(L + r, T, 1) +
            " L " + tx + " " + T +
            " L " + tx + " " + (ty + r) + arc(tx + r, ty, 1) +
            " L " + (R - r) + " " + ty + arc(R, ty + r, 1) +
            " L " + R + " " + (B - r) + arc(R - r, B, 1) +
            " L " + (L + r) + " " + B + arc(L, B - r, 1) + " Z";
    g.appendChild(el("path", { class: "sys-container sys-container--body", d: d }));
    g.appendChild(el("path", { class: "sys-container__tab",
      d: "M " + tx + " " + T + " L " + tx + " " + (ty + r) + arc(tx + r, ty, 1) +
         " L " + (R - r) + " " + ty + arc(R, ty + r, 1) + " L " + R + " " + T + " Z" }));
    g.appendChild(el("path", { class: "sys-container__seam", d: "M " + tx + " " + T + " L " + R + " " + T }));
    g.appendChild(text(tx + (R - tx) / 2, ty + 24, isEn && t.labelEn ? t.labelEn : t.label,
      "sys-container__label sys-container__label--body", "middle"));
  }

  function flowLabel(f) {
    var x = f.label[0], ry = f.label[1], anchor = f.label[2];
    /* labels inside a container sit on its fill, not on the page */
    var inside = CONTAINERS.some(function (c) {
      return x > c.x && x < c.x + c.w && ry > c.y && ry < c.y + c.h;
    });
    var g = el("g", { class: "sys-flabel sys-flabel--" + f.transport + " is-on" + (inside ? " sys-flabel--in" : "") });

    if (f.label.length > 3) {
      /* vertical arrow: stack the items (wrapped) beside the arrow */
      var rows = [];
      f._lines.forEach(function (s) { rows = rows.concat(wrap(s, f.label[4])); });
      var top = f.label[3] === "top" ? ry
              : f.label[3] === "bottom" ? ry - (rows.length - 1) * LINE_H
              : ry + 4.5 - (rows.length - 1) * LINE_H / 2;   /* "middle": centred on the arrow */
      rows.forEach(function (s, i) {
        g.appendChild(text(x, top + i * LINE_H, s, "sys-flabel__item", anchor));
      });
    } else if (f.fit && textWidth(f._lines.join("・")) > f.fit[0]) {
      /* horizontal arrow, too long for one line: one item per line, stacked
       * away from the neighbouring arrow ("up" above it, "down" below it) */
      var items = [];
      f._lines.forEach(function (s) { items = items.concat(wrap(s, f.fit[0])); });
      items.forEach(function (s, i) {
        var y = f.fit[1] === "up" ? ry - 8 - (items.length - 1 - i) * LINE_H
                                  : ry + 21 + i * LINE_H;
        g.appendChild(text(x, y, s, "sys-flabel__item", anchor));
      });
    } else {
      /* horizontal arrow: one line just above it */
      g.appendChild(text(x, ry - 8, f._lines.join("・").replace(/\u200b/g, ""), "sys-flabel__item", anchor));
    }
    return g;
  }

  /* ---- transport legend (one row under the diagram, as in ros-detail) ---- */
  function legend(isEn) {
    var g  = el("g", { class: "sys-legend" });
    var rows = [
      ["ws",     "WebSocket"],
      ["webrtc", "WebRTC"],
      ["rest",   "REST API"],
    ];
    rows.forEach(function (row, i) {
      var lx = 40 + i * 200, ly = 552;
      g.appendChild(el("line", { class: "sys-legend__line sys-legend__line--" + row[0],
        x1: lx, y1: ly, x2: lx + 32, y2: ly }));
      g.appendChild(text(lx + 42, ly + 4, row[1], "sys-legend__label", "start"));
    });
    return g;
  }

  /* ---- init -------------------------------------------------------------- */
  function init() {
    var svgs = document.querySelectorAll(".sys-svg");
    for (var i = 0; i < svgs.length; i++) build(svgs[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();

  window.sysmapBuild = build;
})();
