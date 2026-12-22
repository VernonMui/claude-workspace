/* Site navigation for the QOD workspace.
   - On every results page: adds a "Previous / Main Menu / Next" bar at the top and bottom,
     following the reading order on the package's Start Here page.
   - Opens .md links in the reader page (read.html), so they show as formatted pages.
   - Makes table rows that hold a link clickable as a whole.
   The Main Menu (index.html) and the reader (read.html) use the helpers below too. */
(function () {
  "use strict";

  var me = document.currentScript;
  var ROOT = new URL("../", me.src).href;              // the site's top folder
  var Q = (window.QODNAV = window.QODNAV || {});
  Q.ROOT = ROOT;

  /* ---------- small helpers ---------- */
  function encPath(p) { return p.split("/").map(encodeURIComponent).join("/"); }
  function base(p) { return p.split("/").pop(); }
  function stem(p) { return base(p).replace(/\.(md|html)$/i, ""); }
  function ext(p) { var m = /\.(md|html)$/i.exec(p); return m ? "." + m[1].toLowerCase() : ""; }

  Q.linkFor = function (path) {
    if (ext(path) === ".md") return ROOT + "site-files/read.html?file=" + encodeURIComponent(path);
    if (/\.(csv|py)$/i.test(path)) {            // GitHub shows these on screen; a direct link would only download them
      var S = window.SITE;
      return "https://github.com/" + S.owner + "/" + S.repo + "/blob/" + S.branch + "/" + encPath(path);
    }
    return ROOT + encPath(path);
  };
  Q.menuLink = ROOT + "index.html";

  Q.prettyName = function (path) {
    var s = stem(path);
    if (/^00_START_HERE/i.test(s)) return "Start Here (results front page)";
    if (path === "README.md") return "Welcome page";
    if (/\.(csv|py)$/i.test(path)) return base(path);
    return s.replace(/_v\d+$/i, "").replace(/_/g, " ").replace(/\bqod\b/gi, "QOD")
            .replace(/^./, function (c) { return c.toUpperCase(); });
  };
  Q.version = function (path) { var m = /_v(\d+)\.(md|html)$/i.exec(path); return m ? "v" + m[1] : ""; };
  Q.noteFor = function (path) {
    var notes = (window.SITE && window.SITE.notes) || {}, s = stem(path), best = "";
    Object.keys(notes).forEach(function (k) {
      if (s.indexOf(k) === 0 && k.length > best.length) best = k;
    });
    return best ? notes[best] : "";
  };

  /* The path of the current page, counted from the site's top folder. */
  Q.currentPath = function () {
    var here = location.href.split("#")[0].split("?")[0];
    if (here.indexOf(ROOT) !== 0) return "";
    return decodeURIComponent(here.slice(ROOT.length));
  };

  /* ---------- reading order inside a results package ---------- */
  var PKG_RE = /^(.*?QOD_Output_Package_(v\d+)_[^/]*\/)/;
  Q.packageOf = function (path) { var m = PKG_RE.exec(path); return m ? { dir: m[1], ver: m[2] } : null; };
  Q.packageOrder = function (path) {
    var pkg = Q.packageOf(path);
    if (!pkg || !window.SITE) return null;
    return window.SITE.readingOrder.map(function (r) { return pkg.dir + r[0] + r[1] + "_" + pkg.ver + r[2]; });
  };

  /* ---------- the file list (asks GitHub, falls back to the saved list) ---------- */
  Q.getFiles = function () {
    var S = window.SITE, key = "qod-files-all-" + S.branch;
    try {
      var cached = JSON.parse(sessionStorage.getItem(key) || "null");
      if (cached && Date.now() - cached.t < 10 * 60 * 1000) return Promise.resolve(cached.files);
    } catch (e) { /* ignore */ }
    var url = "https://api.github.com/repos/" + S.owner + "/" + S.repo + "/git/trees/" + S.branch + "?recursive=1";
    return fetch(url).then(function (r) {
      if (!r.ok) throw new Error("GitHub said " + r.status);
      return r.json();
    }).then(function (j) {
      var files = j.tree.filter(function (t) {
        return t.type === "blob" && /\.(md|html|csv|py)$/i.test(t.path) &&
               t.path.indexOf("site-files/") !== 0 && t.path !== "index.html";
      }).map(function (t) { return t.path; });
      try { sessionStorage.setItem(key, JSON.stringify({ t: Date.now(), files: files })); } catch (e) { /* ignore */ }
      return files;
    }).catch(function () { return S.fallbackFiles.slice(); });
  };

  /* Group and sort the files the way the Main Menu shows them. */
  Q.organize = function (files) {
    var S = window.SITE, groups = {}, top = [];
    S.folders.forEach(function (f) { groups[f.dir] = []; });
    var extra = {};
    files.forEach(function (p) {
      var first = p.split("/")[0];
      if (p.indexOf("/") < 0) top.push(p);
      else if (groups[first]) groups[first].push(p);
      else (extra[first] = extra[first] || []).push(p);
    });

    function rank(dir, p) {
      var rel = p.slice(dir.length + 1), list = (S.order[dir] || []);
      for (var i = 0; i < list.length; i++) if (rel.indexOf(list[i]) === 0 || base(p).indexOf(list[i]) === 0) return i;
      return list.length;
    }
    function sortPlain(dir, arr) {
      return arr.sort(function (a, b) {
        return (rank(dir, a) - rank(dir, b)) || a.localeCompare(b);
      });
    }

    var out = S.folders.map(function (f) {
      var items = groups[f.dir];
      if (f.dir !== "3-Results") return { folder: f, items: sortPlain(f.dir, items), packages: [] };
      // Results: one block per package, in reading order, then anything else.
      var pk = {}, loose = [];
      items.forEach(function (p) {
        var pkg = Q.packageOf(p);
        if (pkg) (pk[pkg.dir] = pk[pkg.dir] || []).push(p); else loose.push(p);
      });
      var packages = Object.keys(pk).sort().reverse().map(function (dir) {
        var order = Q.packageOrder(dir + "x") || [];
        var list = pk[dir].sort(function (a, b) {
          function r(p) {
            var i = order.indexOf(p);
            if (i >= 0) return i * 2;
            var j = order.map(stem).indexOf(stem(p));          // e.g. the .md copy of the Teacher Report
            return j >= 0 ? j * 2 + 1 : 999;
          }
          return (r(a) - r(b)) || a.localeCompare(b);
        });
        return { dir: dir, name: dir.replace(/^3-Results\//, "").replace(/\/$/, ""), items: list };
      });
      return { folder: f, items: sortPlain(f.dir, loose), packages: packages };
    });
    Object.keys(extra).sort().forEach(function (d) {
      out.push({ folder: { dir: d, step: "", title: d.replace(/[-_]/g, " "), blurb: "" },
                 items: sortPlain(d, extra[d]), packages: [] });
    });
    return { top: top, folders: out };
  };

  /* Every file in Main Menu order, for Previous / Next on pages outside a results package. */
  Q.flatOrder = function (org) {
    var all = org.top.slice();
    org.folders.forEach(function (g) {
      all = all.concat(g.items);
      g.packages.forEach(function (p) { all = all.concat(p.items); });
    });
    return all.filter(function (p) { return !/\.(csv|py)$/i.test(p); });   // Previous / Next stays on pages
  };

  /* ---------- the navigation bar ---------- */
  var CSS =
    ".qod-nav{font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;display:grid;" +
    "grid-template-columns:1fr auto 1fr;gap:10px;align-items:center;margin:14px 0 22px;padding:10px 12px;" +
    "background:#f4f6f8;border:1px solid #d8dde3;border-radius:10px;font-size:14px;line-height:1.3}" +
    ".qod-nav.bottom{margin:30px 0 14px}" +
    ".qod-nav a,.qod-nav span.off{display:block;text-decoration:none;color:#1f3a5f;padding:6px 10px;border-radius:7px}" +
    ".qod-nav a:hover{background:#e3e9f0}" +
    ".qod-nav .prev{text-align:left}.qod-nav .next{text-align:right}" +
    ".qod-nav .menu{background:#1f3a5f;color:#fff;font-weight:600;padding:8px 16px}" +
    ".qod-nav .menu:hover{background:#2c5080}" +
    ".qod-nav b{display:block;font-weight:600}" +
    ".qod-nav small{display:block;color:#5b6775;font-size:12px;margin-top:2px}" +
    ".qod-nav span.off{color:#9aa4af}" +
    "tr.qod-row{cursor:pointer}tr.qod-row:hover td{background:#eef3f8}" +
    "@media (max-width:560px){.qod-nav{grid-template-columns:1fr 1fr}.qod-nav .menu{grid-column:1/3;grid-row:1;text-align:center}}" +
    "@media print{.qod-nav{display:none}}";
  function injectCss() {
    if (document.getElementById("qod-nav-css")) return;
    var s = document.createElement("style"); s.id = "qod-nav-css"; s.textContent = CSS;
    document.head.appendChild(s);
  }

  function side(cls, arrow, path) {
    if (!path) {
      var off = document.createElement("span");
      off.className = cls + " off";
      off.innerHTML = cls === "prev" ? "<b>&larr; Previous</b><small>This is the first page</small>"
                                     : "<b>Next &rarr;</b><small>This is the last page</small>";
      return off;
    }
    var a = document.createElement("a");
    a.className = cls; a.href = Q.linkFor(path);
    var b = document.createElement("b"); b.innerHTML = arrow;
    var s = document.createElement("small"); s.textContent = Q.prettyName(path);
    a.appendChild(b); a.appendChild(s);
    return a;
  }
  Q.buildBar = function (prev, next, where) {
    injectCss();
    var nav = document.createElement("nav");
    nav.className = "qod-nav " + where;
    nav.setAttribute("aria-label", "Page navigation");
    nav.appendChild(side("prev", "&larr; Previous", prev));
    var m = document.createElement("a"); m.className = "menu"; m.href = Q.menuLink; m.textContent = "Main Menu";
    nav.appendChild(m);
    nav.appendChild(side("next", "Next &rarr;", next));
    return nav;
  };
  Q.addBars = function (container, list, current) {
    var i = list.indexOf(current);
    if (i < 0) i = list.map(stem).indexOf(stem(current));   // e.g. the .md copy of the Teacher Report
    var prev = i > 0 ? list[i - 1] : null, next = i >= 0 && i < list.length - 1 ? list[i + 1] : null;
    container.insertBefore(Q.buildBar(prev, next, "top"), container.firstChild);
    container.appendChild(Q.buildBar(prev, next, "bottom"));
  };

  /* Send .md links to the reader, and make rows with a link clickable. */
  Q.fixLinks = function (scope, fromUrl) {
    Array.prototype.forEach.call(scope.querySelectorAll("a[href]"), function (a) {
      var raw = a.getAttribute("href");
      if (/^(#|mailto:|[a-z]+:\/\/)/i.test(raw) && raw.indexOf(ROOT) !== 0) return;
      var abs = new URL(raw, fromUrl || location.href).href.split("#")[0];
      if (abs.indexOf(ROOT) !== 0) return;
      var rel = decodeURIComponent(abs.slice(ROOT.length));
      if (/\.md$/i.test(rel)) a.href = Q.linkFor(rel);
    });
    Array.prototype.forEach.call(scope.querySelectorAll("tr"), function (tr) {
      var a = tr.querySelector("a[href]");
      if (!a || tr.closest(".qod-nav")) return;
      tr.classList.add("qod-row");
      tr.addEventListener("click", function (e) {
        if (e.target.closest("a") || (window.getSelection && String(window.getSelection()))) return;
        location.href = a.href;
      });
    });
  };

  /* ---------- run on results pages ---------- */
  function ensureConfig(cb) {
    if (window.SITE) return cb();
    var s = document.createElement("script");
    s.src = ROOT + "site-files/site-config.js";
    s.onload = cb;
    document.head.appendChild(s);
  }
  function onReady(cb) {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", cb); else cb();
  }

  if (me.getAttribute("data-page") !== "self") {
    onReady(function () {
      ensureConfig(function () {
        var cur = Q.currentPath();
        var order = Q.packageOrder(cur);
        Q.fixLinks(document.body);
        injectCss();
        if (order) Q.addBars(document.body, order, cur);
        else { // any other page: just a Main Menu bar
          document.body.insertBefore(Q.buildBar(null, null, "top"), document.body.firstChild);
        }
      });
    });
  }
})();
