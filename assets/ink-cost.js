(function () {
  var data = window.INK_COST;
  if (!data) return;
  var form = document.getElementById("ink-cost");
  if (!form) return;

  var families = data.families || [];
  var printers = data.printers || [];
  var yields = data.yields || {};
  var familyById = {};
  families.forEach(function (f) { familyById[f.id] = f; });
  var printerById = {};
  printers.forEach(function (p) { printerById[p.id] = p; });

  function $(id) { return document.getElementById(id); }
  function money(n) {
    if (!isFinite(n)) return "n/a";
    if (Math.abs(n) < 0.01) return "$" + n.toFixed(4);
    if (Math.abs(n) < 1) return "$" + n.toFixed(3);
    return "$" + n.toFixed(2);
  }
  function printerLabel(url) {
    var id = String(url || "").replace("/printers/", "").replace(/\/$/, "");
    return printerById[id] ? printerById[id].name : id;
  }
  function num(el) {
    var v = parseFloat(el && el.value);
    return isFinite(v) ? v : NaN;
  }
  function fillSelect(sel, rows, valueKey, labelKey) {
    sel.innerHTML = "";
    rows.forEach(function (r) {
      var o = document.createElement("option");
      o.value = r[valueKey];
      o.textContent = r[labelKey];
      sel.appendChild(o);
    });
  }
  function currentPick() {
    var checked = form.querySelector('input[name="pick"]:checked');
    return checked ? checked.value : "family";
  }
  function familyFromPrinter(pid) {
    var p = printerById[pid];
    if (!p || !p.families.length) return "";
    var withYield = p.families.filter(function (id) { return yields[id]; });
    return (withYield[0] || p.families[0] || "");
  }
  function selectedFamily(side) {
    if (side === "b") {
      var bPick = form.querySelector('input[name="b-pick"]:checked');
      if (!bPick || bPick.value === "same") return selectedFamily("a");
      return $("b-family").value;
    }
    if (currentPick() === "printer") return familyFromPrinter($("printer").value);
    return $("family").value;
  }
  function sizeKeys(fid) {
    var y = yields[fid];
    if (!y) return [];
    return Object.keys(y.sizes);
  }
  function fillSizes(sel, fid, prefer) {
    var keys = sizeKeys(fid);
    sel.innerHTML = "";
    if (!keys.length) {
      var o = document.createElement("option");
      o.value = "";
      o.textContent = "No published yield";
      sel.appendChild(o);
      return;
    }
    keys.forEach(function (k) {
      var o = document.createElement("option");
      o.value = k;
      o.textContent = yields[fid].sizes[k].label;
      sel.appendChild(o);
    });
    if (prefer && keys.indexOf(prefer) >= 0) sel.value = prefer;
  }
  function priceFields(fid, size) {
    var y = yields[fid];
    if (!y || !y.sizes[size]) return [];
    var s = y.sizes[size];
    var fields = [];
    if (s.black) fields.push(["black", "Black price", s.black]);
    if (s.color) fields.push(["color", "Color price", s.color]);
    if (s.cyan) fields.push(["cyan", "Cyan price", s.cyan]);
    if (s.magenta) fields.push(["magenta", "Magenta price", s.magenta]);
    if (s.yellow) fields.push(["yellow", "Yellow price", s.yellow]);
    if (s.color_set) {
      fields.push(["cyan", "Cyan bottle price", { sku: "Cyan", pages: s.color_set.pages, as_printed: s.color_set.as_printed }]);
      fields.push(["magenta", "Magenta bottle price", { sku: "Magenta", pages: s.color_set.pages, as_printed: s.color_set.as_printed }]);
      fields.push(["yellow", "Yellow bottle price", { sku: "Yellow", pages: s.color_set.pages, as_printed: s.color_set.as_printed }]);
    }
    return fields;
  }
  function renderPrices(side) {
    var fid = selectedFamily(side);
    var size = $(side + "-size").value;
    var box = $(side + "-prices");
    box.innerHTML = "";
    var y = yields[fid];
    if (!y) {
      box.innerHTML = "<p class=\"note\">This family is in the catalog, but the manufacturer pages quoted on this site do not print a page yield. The calculator will not invent one.</p>";
      return;
    }
    priceFields(fid, size).forEach(function (f) {
      var id = side + "-price-" + f[0];
      var p = document.createElement("p");
      var lab = document.createElement("label");
      lab.setAttribute("for", id);
      lab.textContent = f[1] + " (" + f[2].sku + ", " + f[2].as_printed + ")";
      var inp = document.createElement("input");
      inp.id = id;
      inp.name = id;
      inp.type = "number";
      inp.min = "0";
      inp.step = "0.01";
      inp.inputMode = "decimal";
      inp.required = true;
      p.appendChild(lab);
      p.appendChild(inp);
      box.appendChild(p);
    });
    var note = document.createElement("p");
    note.className = "note";
    note.textContent = y.method + " Checked " + y.checked + ". " + y.note;
    box.appendChild(note);
  }
  function catalogLinks() {
    var bits = [];
    var fid = selectedFamily("a");
    var fam = familyById[fid];
    if (fam) bits.push('<a href="' + fam.url + '">' + fam.name + "</a>");
    if (currentPick() === "printer" && printerById[$("printer").value]) {
      var p = printerById[$("printer").value];
      bits.push('<a href="' + p.url + '">' + p.name + "</a>");
    } else if (fam && fam.printers && fam.printers[0]) {
      bits.push('<a href="' + fam.printers[0] + '">a printer that uses it</a>');
    }
    $("catalog-links").innerHTML = bits.length ? "Catalog pages: " + bits.join(" · ") : "";
    var from = $("family-from-printer");
    if (currentPick() === "printer") {
      var pr = printerById[$("printer").value];
      from.hidden = false;
      if (!pr) from.textContent = "";
      else if (!pr.families.length) from.textContent = "This printer page does not list a cartridge family.";
      else {
        from.innerHTML = "This printer lists " + pr.families.map(function (id) {
          var f = familyById[id];
          return f ? '<a href="' + f.url + '">' + f.name + "</a>" : id;
        }).join(", ") + ". The estimate uses " + (familyById[fid] ? familyById[fid].name : fid) + ".";
      }
    } else {
      from.hidden = true;
    }
  }
  function refreshSide(side, preferSize) {
    fillSizes($(side + "-size"), selectedFamily(side), preferSize);
    renderPrices(side);
  }
  function refreshAll(keepPrices) {
    var saved = keepPrices ? readPrices() : null;
    $("family-wrap").hidden = currentPick() !== "family";
    $("printer-wrap").hidden = currentPick() !== "printer";
    var bOther = form.querySelector('input[name="b-pick"]:checked');
    $("b-family-wrap").hidden = !(bOther && bOther.value === "other");
    $("b-fields").hidden = !$("compare").checked;
    refreshSide("a");
    refreshSide("b", selectedFamily("b") === selectedFamily("a") && sizeKeys(selectedFamily("a")).indexOf("xl") >= 0 ? "xl" : null);
    if (saved) writePrices(saved);
    catalogLinks();
  }
  function readPrices() {
    var out = {};
    form.querySelectorAll("input[type=number]").forEach(function (inp) { out[inp.id] = inp.value; });
    return out;
  }
  function writePrices(saved) {
    Object.keys(saved).forEach(function (id) {
      if ($(id) && saved[id] !== "") $(id).value = saved[id];
    });
  }
  function sideCost(side) {
    var fid = selectedFamily(side);
    var y = yields[fid];
    var size = $(side + "-size").value;
    if (!y || !y.sizes[size]) {
      return { ok: false, reason: "No published page yield for this family." };
    }
    var prices = {};
    var missing = false;
    priceFields(fid, size).forEach(function (f) {
      var v = num($(side + "-price-" + f[0]));
      if (!isFinite(v) || v < 0) missing = true;
      prices[f[0]] = v;
    });
    if (missing) return { ok: false, reason: "Enter each supply price for setup " + side.toUpperCase() + "." };
    var s = y.sizes[size];
    var blackOnColor = $("black-on-color").checked;
    var mono = null;
    var color = null;
    if (s.black) mono = prices.black / s.black.pages;
    if (y.color_model === "tri" && s.color) {
      color = prices.color / s.color.pages;
      if (blackOnColor && mono !== null) color += mono;
    } else if (y.color_model === "cmy" && s.cyan) {
      color = prices.cyan / s.cyan.pages + prices.magenta / s.magenta.pages + prices.yellow / s.yellow.pages;
      if (blackOnColor && mono !== null) color += mono;
    } else if (y.color_model === "tank" && s.color_set) {
      color = (prices.cyan + prices.magenta + prices.yellow) / s.color_set.pages;
      if (blackOnColor && mono !== null) color += mono;
    }
    return {
      ok: true,
      fid: fid,
      family: familyById[fid],
      yield: y,
      size: size,
      label: s.label,
      mono: mono,
      color: color,
      prices: prices,
      printer: num($(side + "-printer-price"))
    };
  }
  function mixCost(side, ppm, colorShare) {
    var yearPages = ppm * 12;
    var colorPages = yearPages * colorShare;
    var monoPages = yearPages - colorPages;
    var annual = 0;
    if (side.mono !== null) annual += monoPages * side.mono;
    else if (monoPages > 0) return null;
    if (colorPages > 0) {
      if (side.color === null) {
        if (side.mono === null) return null;
        annual += colorPages * side.mono;
        return { annual: annual, monthly: annual / 12, blended: yearPages ? annual / yearPages : null, yearPages: yearPages, colorMissing: true };
      }
      annual += colorPages * side.color;
    }
    var blended = yearPages ? annual / yearPages : null;
    return { annual: annual, monthly: annual / 12, blended: blended, yearPages: yearPages };
  }
  function resultBlock(title, side, mix, printerPrice) {
    var html = "<h3>" + title + ": " + side.label + "</h3>";
    html += "<p>Mono cost per page: <strong>" + (side.mono === null ? "not estimated" : money(side.mono)) + "</strong>. ";
    html += "Color cost per page: <strong>" + (side.color === null ? "not estimated" : money(side.color)) + "</strong>.</p>";
    html += "<p>Yearly consumables at this volume: <strong>" + money(mix.annual) + "</strong>. Monthly: " + money(mix.monthly) + ".</p>";
    if (isFinite(printerPrice) && printerPrice > 0 && mix.monthly > 0) {
      html += "<p>Printer replacement break-even: <strong>" + (printerPrice / mix.monthly).toFixed(1) + " months</strong> of this consumables spend equal the printer price you entered (" + money(printerPrice) + ").</p>";
    }
    if (side.family) html += '<p class="note"><a href="' + side.family.url + '">' + side.family.name + "</a>";
    if (currentPick() === "printer" && printerById[$("printer").value]) {
      var chosen = printerById[$("printer").value];
      html += ' · <a href="' + chosen.url + '">' + chosen.name + "</a>";
    } else if (side.family && side.family.printers && side.family.printers.length) {
      html += ' · <a href="' + side.family.printers[0] + '">' + printerLabel(side.family.printers[0]) + "</a>";
    }
    html += ".</p>";
    html += '<p class="note">' + side.yield.method + " Yields are approximate.</p>";
    return html;
  }
  function shareUrl() {
    var q = new URLSearchParams();
    q.set("pick", currentPick());
    if (currentPick() === "printer") q.set("printer", $("printer").value);
    q.set("a", selectedFamily("a"));
    q.set("asize", $("a-size").value);
    priceFields(selectedFamily("a"), $("a-size").value).forEach(function (f) {
      var el = $("a-price-" + f[0]);
      if (el && el.value !== "") q.set("ap" + f[0], el.value);
    });
    if ($("a-printer-price").value) q.set("aprinter", $("a-printer-price").value);
    q.set("ppm", $("ppm").value);
    q.set("color", $("color-share").value);
    q.set("black", $("black-on-color").checked ? "1" : "0");
    if ($("compare").checked) {
      q.set("compare", "1");
      var bPick = form.querySelector('input[name="b-pick"]:checked');
      q.set("bpick", bPick ? bPick.value : "same");
      q.set("b", selectedFamily("b"));
      q.set("bsize", $("b-size").value);
      priceFields(selectedFamily("b"), $("b-size").value).forEach(function (f) {
        var el = $("b-price-" + f[0]);
        if (el && el.value !== "") q.set("bp" + f[0], el.value);
      });
      if ($("b-printer-price").value) q.set("bprinter", $("b-printer-price").value);
    }
    return location.pathname + "?" + q.toString();
  }
  function applyQuery() {
    var q = new URLSearchParams(location.search);
    if (![...q.keys()].length) return;
    if (q.get("pick") === "printer") {
      form.querySelector('input[name="pick"][value="printer"]').checked = true;
    }
    fillSelect($("family"), families, "id", "name");
    fillSelect($("b-family"), families, "id", "name");
    fillSelect($("printer"), printers, "id", "name");
    if (q.get("a") && familyById[q.get("a")]) $("family").value = q.get("a");
    if (q.get("printer") && printerById[q.get("printer")]) $("printer").value = q.get("printer");
    if (q.get("compare") === "1") $("compare").checked = true;
    if (q.get("compare") === "0") $("compare").checked = false;
    if (q.get("bpick") === "other") form.querySelector('input[name="b-pick"][value="other"]').checked = true;
    if (q.get("b") && familyById[q.get("b")]) $("b-family").value = q.get("b");
    refreshAll(false);
    if (q.get("asize")) { $("a-size").value = q.get("asize"); renderPrices("a"); }
    if (q.get("bsize")) { $("b-size").value = q.get("bsize"); renderPrices("b"); }
    ["black", "color", "cyan", "magenta", "yellow"].forEach(function (k) {
      if (q.get("ap" + k) && $("a-price-" + k)) $("a-price-" + k).value = q.get("ap" + k);
      if (q.get("bp" + k) && $("b-price-" + k)) $("b-price-" + k).value = q.get("bp" + k);
    });
    if (q.get("aprinter")) $("a-printer-price").value = q.get("aprinter");
    if (q.get("bprinter")) $("b-printer-price").value = q.get("bprinter");
    if (q.get("ppm")) $("ppm").value = q.get("ppm");
    if (q.get("color")) $("color-share").value = q.get("color");
    if (q.get("black") === "0") $("black-on-color").checked = false;
    catalogLinks();
    if (q.get("apblack") || q.get("apcolor") || q.get("apcyan")) form.requestSubmit();
  }

  fillSelect($("family"), families, "id", "name");
  fillSelect($("b-family"), families, "id", "name");
  fillSelect($("printer"), printers, "id", "name");
  if (familyById["hp-67"]) $("family").value = "hp-67";
  if (familyById["hp-67"]) $("b-family").value = "hp-67";
  refreshAll(false);
  if (sizeKeys("hp-67").indexOf("xl") >= 0) {
    $("b-size").value = "xl";
    renderPrices("b");
  }

  form.addEventListener("change", function (e) {
    var t = e.target;
    if (!t) return;
    if (t.id === "a-size" || t.id === "b-size") {
      renderPrices(t.id.charAt(0));
      catalogLinks();
      return;
    }
    if (t.name === "pick" || t.id === "family" || t.id === "printer" || t.id === "compare" || t.name === "b-pick" || t.id === "b-family") {
      refreshAll(true);
    }
  });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var status = $("cost-status");
    var out = $("cost-results");
    var ppm = num($("ppm"));
    var colorShare = num($("color-share")) / 100;
    if (!isFinite(ppm) || ppm <= 0) {
      status.textContent = "Enter pages per month as a number above zero.";
      out.hidden = true;
      return;
    }
    if (!isFinite(colorShare) || colorShare < 0 || colorShare > 1) {
      status.textContent = "Color share must be between 0 and 100.";
      out.hidden = true;
      return;
    }
    var a = sideCost("a");
    if (!a.ok) {
      status.textContent = a.reason;
      out.hidden = true;
      return;
    }
    var mixA = mixCost(a, ppm, colorShare);
    if (!mixA) {
      status.textContent = "This setup has no published color yield, and no black yield either, so the mix cannot be costed.";
      out.hidden = true;
      return;
    }
    var html = resultBlock("Setup A", a, mixA, a.printer);
    if (mixA.colorMissing) html += "<p>Setup A has no single published color yield, so color pages are costed at the black cost per page. That is a floor, not a color estimate.</p>";
    if ($("compare").checked) {
      var b = sideCost("b");
      if (!b.ok) {
        status.textContent = b.reason;
        out.hidden = true;
        return;
      }
      var mixB = mixCost(b, ppm, colorShare);
      if (!mixB) {
        status.textContent = "Setup B cannot cover the mono and color mix you entered.";
        out.hidden = true;
        return;
      }
      html += resultBlock("Setup B", b, mixB, b.printer);
      if (mixB.colorMissing) html += "<p>Setup B has no single published color yield, so color pages are costed at the black cost per page. That is a floor, not a color estimate.</p>";
      var diff = mixA.annual - mixB.annual;
      if (Math.abs(diff) < 0.005) html += "<p>At these prices and yields, the two setups cost about the same per year.</p>";
      else if (diff > 0) html += "<p>Setup B is about <strong>" + money(diff) + "</strong> less per year at this volume.</p>";
      else html += "<p>Setup A is about <strong>" + money(-diff) + "</strong> less per year at this volume.</p>";
      if (isFinite(a.printer) && isFinite(b.printer) && a.printer >= 0 && b.printer >= 0) {
        var extra = b.printer - a.printer;
        var save = mixA.monthly - mixB.monthly;
        if (extra > 0 && save > 0) html += "<p>If setup B needs a printer that costs " + money(extra) + " more, the monthly consumables gap recovers that extra in about <strong>" + (extra / save).toFixed(1) + " months</strong>.</p>";
        else if (extra < 0 && save < 0) html += "<p>If setup A needs a printer that costs " + money(-extra) + " more, the monthly consumables gap recovers that extra in about <strong>" + ((-extra) / (-save)).toFixed(1) + " months</strong>.</p>";
      }
    }
    html += "<p class=\"note\">These figures use the approximate yields above and the prices you typed. They leave out paper, and they leave out extra ink a printer may use while cleaning.</p>";
    out.innerHTML = html;
    out.hidden = false;
    status.textContent = "Estimate updated. The address bar now holds a shareable link.";
    history.replaceState(null, "", shareUrl());
  });
  $("share-link").addEventListener("click", function () {
    var url = location.origin + shareUrl();
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(function () {
        $("cost-status").textContent = "Shareable link copied.";
      }).catch(function () {
        $("cost-status").textContent = url;
      });
    } else {
      $("cost-status").textContent = url;
    }
  });
  applyQuery();
})();
