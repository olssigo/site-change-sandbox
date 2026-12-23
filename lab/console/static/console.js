// The status screen: fetch /state.json, then draw it. Nothing else is stateful.
(function () {
  "use strict";

  var state = null;

  function esc(text) {
    return String(text == null ? "" : text).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function clockText(seconds) {
    seconds = Math.max(0, Math.round(seconds));
    var m = Math.floor(seconds / 60), s = seconds % 60;
    return m + ":" + (s < 10 ? "0" : "") + s;
  }

  function kindBadge(change) {
    var cls = "kind fam-" + change.family + (change.event === "restore" ? " restore" : "");
    var label = change.event === "restore" ? change.kind + " ↩" : change.kind;
    return '<span class="' + cls + '" title="' + esc(change.change) + '">' + esc(label) + "</span>";
  }

  function changeCell(change, when) {
    if (!change) return '<span class="muted">—</span>';
    var text = change.event === "restore" ? "Back to normal: " + change.change : change.change;
    var flavor = change.flavor ? " (" + esc(change.flavor) + ")" : "";
    return kindBadge(change) + " " + esc(text) + flavor + '<div class="muted">' + when + "</div>";
  }

  var columns = [
    { title: "Page", cell: function (row) {
      return esc(row.heading) + '<div class="key">' + esc(row.page) + " · " + esc(row.lang) + "</div>";
    } },
    { title: "Site", cell: function (row) { return esc(row.brand) + '<div class="key">' + esc(row.site) + "</div>"; } },
    { title: "Step", cell: function (row) { return String(row.step); } },
    { title: "Last change", cell: function (row) {
      var c = row.last_change;
      return changeCell(c, c ? "minute " + c.at + (c.lasting === "temporary" && c.event === "change" ? ", until " + c.until : "") : "");
    } },
    { title: "Next change", cell: function (row) {
      var c = row.next_change;
      return changeCell(c, c ? "minute " + c.at + " · in " + clockText(c.in_seconds) : "");
    } },
    { title: "Status", cell: function (row) { return '<span class="status-' + esc(row.status) + '">' + esc(row.status) + "</span>"; } },
    { title: "Open", cell: function (row) {
      return '<a href="' + esc(row.url) + '" target="_blank" rel="noopener">page</a> · ' +
        '<a href="' + esc(row.step_url) + '" target="_blank" rel="noopener">?step=' + row.step + "</a> · " +
        '<a href="/truth?page=' + encodeURIComponent(row.page) + "&step=" + row.step + '" target="_blank" rel="noopener">truth</a>';
    } }
  ];

  function drawClock(s) {
    var c = s.clock, el = document.getElementById("clock");
    if (!c.started) {
      el.innerHTML = "<strong>Waiting for start</strong> · every page stays at step 0 · seed " + esc(s.seed);
    } else {
      el.innerHTML = "<strong>Step " + c.step + " / " + c.last_step + "</strong> · elapsed " + clockText(c.elapsed_seconds) +
        " · remaining " + clockText(c.remaining_seconds) + " · started " + esc(c.started_at) + " · seed " + esc(s.seed);
    }
    document.getElementById("start").disabled = c.started;
  }

  function drawTimeline(s) {
    var last = s.clock.last_step, parts = [];
    var pct = function (step) { return (100 * step / last).toFixed(3) + "%"; };
    parts.push('<div class="tail" style="left:' + pct(s.run_minutes) + ';right:0" title="Quiet tail"></div>');
    s.timeline.forEach(function (e) {
      var fam = e.kind.charAt(0), color = "var(--" + fam + ")";
      var end = e.until != null ? e.until : (e.span > 1 ? e.at + e.span - 1 : null);
      if (end != null) {
        parts.push('<div class="span" style="left:' + pct(e.at) + ";width:" + pct(end - e.at) + ";background:" + color + '"></div>');
      }
      parts.push('<div class="tick" style="left:' + pct(e.at) + ";background:" + color + '" title="minute ' + e.at + " · " +
        esc(e.kind) + " · " + esc(e.page) + '"></div>');
    });
    var now = s.clock.started ? s.clock.elapsed_seconds / s.clock.step_seconds : 0;
    parts.push('<div class="now" style="left:' + pct(Math.min(now, last)) + '" title="Now"></div>');
    document.getElementById("timeline").innerHTML = parts.join("");
    document.getElementById("legend").innerHTML = Object.keys(s.families).map(function (f) {
      return '<span><i style="background:var(--' + f + ')"></i>' + f + " · " + esc(s.families[f]) + "</span>";
    }).join("");
  }

  function drawTable(s) {
    var table = document.getElementById("pages");
    table.tHead.innerHTML = "<tr>" + columns.map(function (c) { return "<th>" + esc(c.title) + "</th>"; }).join("") + "</tr>";
    table.tBodies[0].innerHTML = s.pages.map(function (row) {
      return '<tr class="' + (row.control ? "control" : "") + '">' +
        columns.map(function (c) { return "<td>" + c.cell(row, s) + "</td>"; }).join("") + "</tr>";
    }).join("");
  }

  function draw(s) {
    state = s;
    drawClock(s);
    drawTimeline(s);
    drawTable(s);
  }

  function refresh() {
    return fetch("/state.json", { cache: "no-store" }).then(function (r) { return r.json(); }).then(draw);
  }

  function post(path) {
    return fetch(path, { method: "POST" }).then(refresh);
  }

  document.getElementById("start").addEventListener("click", function () { post("/start"); });
  document.getElementById("reset").addEventListener("click", function () {
    if (window.confirm("Reset the clock to step 0?")) post("/reset");
  });

  function loop() {
    refresh().catch(function () {}).then(function () {
      var wait = state ? state.refresh_seconds * 1000 : 2000;
      window.setTimeout(loop, wait);
    });
  }

  window.lab = { columns: columns, draw: draw, refresh: refresh, state: function () { return state; } };
  loop();
})();
