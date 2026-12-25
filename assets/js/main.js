/* Srijan Research Support — shared script (vanilla JS, no dependencies) */
(function () {
  "use strict";

  var WA_NUMBER = "917027391838";
  var EMAIL = "info@srijanresearch.com";
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  /* ---------------- Toast ---------------- */
  var toastEl;
  function toast(msg) {
    if (!toastEl) {
      toastEl = document.createElement("div");
      toastEl.className = "toast";
      toastEl.setAttribute("role", "status");
      toastEl.setAttribute("aria-live", "polite");
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastEl._t);
    toastEl._t = setTimeout(function () { toastEl.classList.remove("show"); }, 2200);
  }

  /* ---------------- Header: scroll state + mobile nav ---------------- */
  var header = $(".site-header");
  var toTop = $(".fab-top");
  function onScroll() {
    var y = window.scrollY || window.pageYOffset;
    if (header) header.classList.toggle("is-scrolled", y > 8);
    if (toTop) toTop.classList.toggle("is-visible", y > 700);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
  if (toTop) toTop.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" }); });

  var navToggle = $(".nav-toggle");
  var nav = $("#main-nav");
  if (navToggle && nav) {
    navToggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
      navToggle.innerHTML = open ? navToggle.dataset.close : navToggle.dataset.open;
    });
    $$("a", nav).forEach(function (a) {
      a.addEventListener("click", function () {
        nav.classList.remove("is-open");
        navToggle.setAttribute("aria-expanded", "false");
        navToggle.innerHTML = navToggle.dataset.open;
      });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) { navToggle.click(); navToggle.focus(); }
    });
  }

  /* ---------------- Reveal on scroll ---------------- */
  var reveals = $$(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion) {
    var ro = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-visible"); ro.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveals.forEach(function (el) { ro.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("is-visible"); });
  }

  /* ---------------- On-this-page rail (home) ---------------- */
  var railLinks = $$(".toc-rail a");
  if (railLinks.length && "IntersectionObserver" in window) {
    var map = {};
    railLinks.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var so = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && map[en.target.id]) {
          railLinks.forEach(function (a) { a.classList.remove("is-active"); a.removeAttribute("aria-current"); });
          map[en.target.id].classList.add("is-active");
          map[en.target.id].setAttribute("aria-current", "true");
        }
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) so.observe(s); });
  }

  /* ---------------- Copy to clipboard ---------------- */
  $$("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var text = btn.getAttribute("data-copy");
      var label = btn.querySelector(".copy-label");
      function done() {
        btn.classList.add("is-copied");
        if (label) { label.dataset.orig = label.dataset.orig || label.textContent; label.textContent = "Copied"; }
        toast("Copied: " + text);
        setTimeout(function () { btn.classList.remove("is-copied"); if (label) label.textContent = label.dataset.orig; }, 1800);
      }
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(done, fallback);
      } else { fallback(); }
      function fallback() {
        var ta = document.createElement("textarea");
        ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "absolute"; ta.style.left = "-9999px";
        document.body.appendChild(ta); ta.select();
        try { document.execCommand("copy"); done(); } catch (e) { toast("Press Ctrl+C to copy"); }
        document.body.removeChild(ta);
      }
    });
  });

  /* ---------------- Service Finder ---------------- */
  $$("[data-finder]").forEach(function (finder) {
    var chips = $$("[data-filter]", finder);
    var input = $("[data-search]", finder);
    var cards = $$("[data-cat]", finder);
    var groups = $$("[data-group]", finder);
    var countEl = $("[data-count]", finder);
    var emptyEl = $("[data-empty]", finder);
    var moreBtn = $("[data-more]", finder);
    var limit = parseInt(finder.getAttribute("data-limit") || "0", 10);
    var expanded = !limit;
    var current = "all";

    function apply() {
      var q = (input && input.value || "").trim().toLowerCase();
      var shown = 0, matched = 0;
      var capped = !expanded && current === "all" && !q;
      cards.forEach(function (c) {
        var okCat = current === "all" || c.getAttribute("data-cat") === current;
        var okText = !q || (c.getAttribute("data-text") || "").indexOf(q) !== -1;
        var ok = okCat && okText;
        if (ok) matched++;
        if (ok && capped && matched > limit) ok = false;
        c.hidden = !ok;
        if (ok) { shown++; c.classList.add("is-visible"); }
      });
      if (moreBtn) moreBtn.hidden = !(capped && matched > limit);
      groups.forEach(function (g) { g.hidden = !$$("[data-cat]", g).some(function (c) { return !c.hidden; }); });
      if (countEl) countEl.textContent = shown === cards.length ? "Showing all " + shown + " services" : "Showing " + shown + " of " + cards.length + " services";
      if (emptyEl) emptyEl.hidden = shown !== 0;
    }
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        current = chip.getAttribute("data-filter");
        chips.forEach(function (c) { var on = c === chip; c.classList.toggle("is-active", on); c.setAttribute("aria-pressed", on ? "true" : "false"); });
        apply();
      });
    });
    if (input) input.addEventListener("input", apply);
    if (moreBtn) moreBtn.addEventListener("click", function () {
      var firstHidden = cards.filter(function (c) { return c.hidden; })[0];
      expanded = true; apply();
      if (firstHidden) { var a = firstHidden.querySelector("a, button"); if (a) a.focus({ preventScroll: true }); }
    });
    finder._setFilter = function (key) {
      var chip = chips.filter(function (c) { return c.getAttribute("data-filter") === key; })[0];
      if (chip) chip.click();
    };
    apply();
  });

  /* ---------------- "See services" links jump to a filtered finder ---------------- */
  $$("[data-goto-filter]").forEach(function (a) {
    a.addEventListener("click", function () {
      var finder = $("#services [data-finder]");
      if (finder && finder._setFilter) finder._setFilter(a.getAttribute("data-goto-filter"));
    });
  });

  /* ---------------- Count-up numbers ---------------- */
  var counters = $$("[data-countup]");
  if (counters.length && "IntersectionObserver" in window && !reduceMotion) {
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target, end = parseInt(el.getAttribute("data-countup"), 10), t0 = null;
        co.unobserve(el);
        function step(ts) {
          if (!t0) t0 = ts;
          var p = Math.min(1, (ts - t0) / 1200);
          el.textContent = Math.round(end * (1 - Math.pow(1 - p, 3)));
          if (p < 1) requestAnimationFrame(step);
        }
        el.textContent = "0"; requestAnimationFrame(step);
      });
    }, { threshold: 0.6 });
    counters.forEach(function (el) { co.observe(el); });
  }

  /* ---------------- Reviews carousel ---------------- */
  $$("[data-carousel]").forEach(function (car) {
    var slides = $$("[data-slide]", car), dots = $$("[data-dot]", car);
    var prev = $("[data-prev]", car), nextB = $("[data-next]", car);
    var idx = 0, timer = null;
    function show(n) {
      idx = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) { var on = k === idx; s.classList.toggle("is-active", on); if (on) s.removeAttribute("aria-hidden"); else s.setAttribute("aria-hidden", "true"); });
      dots.forEach(function (d, k) { d.classList.toggle("is-active", k === idx); d.setAttribute("aria-current", k === idx ? "true" : "false"); });
    }
    function play() { if (reduceMotion || slides.length < 2) return; stop(); timer = setInterval(function () { show(idx + 1); }, 6000); }
    function stop() { if (timer) clearInterval(timer); timer = null; }
    if (prev) prev.addEventListener("click", function () { show(idx - 1); play(); });
    if (nextB) nextB.addEventListener("click", function () { show(idx + 1); play(); });
    dots.forEach(function (d) { d.addEventListener("click", function () { show(parseInt(d.getAttribute("data-dot"), 10)); play(); }); });
    car.addEventListener("mouseenter", stop); car.addEventListener("mouseleave", play);
    car.addEventListener("focusin", stop); car.addEventListener("focusout", play);
    var sx = null;
    car.addEventListener("touchstart", function (e) { sx = e.touches[0].clientX; }, { passive: true });
    car.addEventListener("touchend", function (e) { if (sx === null) return; var dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 40) { show(idx + (dx < 0 ? 1 : -1)); play(); } sx = null; });
    show(0); play();
  });

  /* ---------------- Hero card tilt (desktop, fine pointer) ---------------- */
  var hero = $(".hero"), msCard = $(".ms-card");
  if (hero && msCard && !reduceMotion && window.matchMedia("(hover: hover) and (pointer: fine) and (min-width: 981px)").matches) {
    hero.addEventListener("mousemove", function (e) {
      var r = msCard.getBoundingClientRect();
      var x = (e.clientX - (r.left + r.width / 2)) / window.innerWidth, y = (e.clientY - (r.top + r.height / 2)) / window.innerHeight;
      msCard.style.setProperty("--ry", (x * 10).toFixed(2) + "deg");
      msCard.style.setProperty("--rx", (-y * 8).toFixed(2) + "deg");
    });
    hero.addEventListener("mouseleave", function () { msCard.style.setProperty("--rx", "0deg"); msCard.style.setProperty("--ry", "0deg"); });
  }

  /* ---------------- Scroll progress ---------------- */
  var prog = $(".scroll-progress span");
  if (prog) {
    var ticking = false;
    function setProg() {
      var h = document.documentElement.scrollHeight - window.innerHeight;
      prog.style.transform = "scaleX(" + (h > 0 ? Math.min(1, window.scrollY / h) : 0) + ")";
      ticking = false;
    }
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(setProg); } }, { passive: true });
    setProg();
  }

  /* ---------------- Generic tabs (journey, indexing, subjects) ---------------- */
  $$("[data-tabs]").forEach(function (wrap) {
    var tabs = $$("[role=tab]", wrap);
    var fill = $(".j-fill", wrap);
    function select(tab, focus) {
      var idx = tabs.indexOf(tab);
      tabs.forEach(function (t, i) {
        var on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.setAttribute("tabindex", on ? "0" : "-1");
        t.classList.toggle("is-done", i < idx);
        var p = document.getElementById(t.getAttribute("aria-controls"));
        if (p) p.hidden = !on;
      });
      if (fill && tabs.length > 1) fill.style.width = (86 * idx / (tabs.length - 1)) + "%";
      if (focus) tab.focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(t); });
      t.addEventListener("keydown", function (e) {
        var n = null;
        if (e.key === "ArrowRight" || e.key === "ArrowDown") n = tabs[(i + 1) % tabs.length];
        if (e.key === "ArrowLeft" || e.key === "ArrowUp") n = tabs[(i - 1 + tabs.length) % tabs.length];
        if (e.key === "Home") n = tabs[0];
        if (e.key === "End") n = tabs[tabs.length - 1];
        if (n) { e.preventDefault(); select(n, true); }
      });
    });
    var initial = tabs.filter(function (t) { return t.getAttribute("aria-selected") === "true"; })[0] || tabs[0];
    if (initial) select(initial);
  });

  /* ---------------- Turnaround estimator ---------------- */
  $$("[data-estimator]").forEach(function (form) {
    var type = $("[name=est-type]", form);
    var size = $("[name=est-size]", form);
    var level = $("[name=est-level]", form);
    var out = $("[data-est-value]", form.parentNode) || $("[data-est-value]");
    var label = $("[data-est-label]", form.parentNode) || $("[data-est-label]");
    var cta = $("[data-est-cta]", form.parentNode) || $("[data-est-cta]");
    function num(el, attr) { var o = el.options[el.selectedIndex]; return parseFloat(o.getAttribute(attr)); }
    function calc() {
      var urgent = (form.querySelector("[name=est-urgency]:checked") || {}).value === "priority";
      var min = num(type, "data-min"), max = num(type, "data-max");
      var m = num(size, "data-mult") * num(level, "data-mult") * (urgent ? 0.65 : 1);
      var lo = Math.max(1, Math.round(min * m)), hi = Math.max(lo + 1, Math.round(max * m));
      if (out) out.textContent = lo + "–" + hi;
      var tname = type.options[type.selectedIndex].text;
      if (label) label.textContent = "working days for " + tname.toLowerCase() + (urgent ? " (priority)" : "");
      if (cta) {
        var msg = "Hello Srijan Research Support! I'd like a quote for " + tname + " (" + size.options[size.selectedIndex].text + ", " +
          level.options[level.selectedIndex].text + (urgent ? ", priority" : "") + "). Estimated timeline shown: " + lo + "-" + hi + " working days.";
        cta.href = "https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(msg);
      }
    }
    form.addEventListener("change", calc);
    form.addEventListener("submit", function (e) { e.preventDefault(); });
    calc();
  });

  /* ---------------- FAQ search + category filter ---------------- */
  $$("[data-faq]").forEach(function (wrap) {
    var input = $("[data-faq-search]", wrap);
    var chips = $$("[data-faq-filter]", wrap);
    var items = $$(".faq-item", wrap);
    var empty = $("[data-faq-empty]", wrap);
    var cat = "all";
    items.forEach(function (it) {
      var q = $(".faq-q", it), a = $(".faq-a", it);
      it._q = q.textContent; it._a = a.textContent;
      it._qe = q; it._ae = a;
    });
    function esc(s) { return s.replace(/[&<>"]/g, function (c) { return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]; }); }
    function hi(text, q) {
      if (!q) return esc(text);
      var i = text.toLowerCase().indexOf(q);
      if (i === -1) return esc(text);
      return esc(text.slice(0, i)) + "<mark>" + esc(text.slice(i, i + q.length)) + "</mark>" + esc(text.slice(i + q.length));
    }
    function apply() {
      var q = (input && input.value || "").trim().toLowerCase();
      var shown = 0;
      items.forEach(function (it) {
        var okCat = cat === "all" || it.getAttribute("data-cat") === cat;
        var okQ = !q || (it._q + " " + it._a).toLowerCase().indexOf(q) !== -1;
        var ok = okCat && okQ;
        it.hidden = !ok;
        it._qe.innerHTML = hi(it._q, q);
        it._ae.innerHTML = hi(it._a, q);
        if (ok) shown++;
        if (q && ok && it._a.toLowerCase().indexOf(q) !== -1) it.open = true;
      });
      if (empty) empty.hidden = shown !== 0;
    }
    chips.forEach(function (c) {
      c.addEventListener("click", function () {
        cat = c.getAttribute("data-faq-filter");
        chips.forEach(function (x) { var on = x === c; x.classList.toggle("is-active", on); x.setAttribute("aria-pressed", on ? "true" : "false"); });
        apply();
      });
    });
    if (input) input.addEventListener("input", apply);
  });

  /* ---------------- Predatory journal checklist ---------------- */
  $$("[data-checklist]").forEach(function (wrap) {
    var boxes = $$("input[type=checkbox]", wrap);
    var meter = $(".risk-meter span", wrap);
    var level = $("[data-risk-level]", wrap);
    var msg = $("[data-risk-msg]", wrap);
    function update() {
      var n = boxes.filter(function (b) { return b.checked; }).length;
      if (meter) meter.style.width = Math.min(100, n / boxes.length * 100 * 1.6) + "%";
      var l, m;
      if (n === 0) { l = "No red flags yet"; m = "Tick anything you have noticed about the journal or the email you received."; }
      else if (n <= 2) { l = "Be careful"; m = "Verify the journal on the official Scopus Sources list and the Web of Science Master Journal List before you submit."; }
      else { l = "High risk"; m = "This looks like a predatory or hijacked journal. Don't pay or submit — talk to us first."; }
      if (level) level.textContent = l + (n ? " · " + n + " flag" + (n > 1 ? "s" : "") : "");
      if (msg) msg.textContent = m;
    }
    boxes.forEach(function (b) { b.addEventListener("change", update); });
    update();
  });

  /* ---------------- Inquiry wizard ---------------- */
  $$("[data-wizard]").forEach(function (wiz) {
    var steps = $$(".wiz-step", wiz);
    var bar = $(".wiz-bar span", wiz);
    var labels = $$(".wiz-steps li", wiz);
    var back = $("[data-wiz-back]", wiz);
    var next = $("[data-wiz-next]", wiz);
    var review = $("[data-wiz-review]", wiz);
    var sendWa = $("[data-wiz-wa]", wiz);
    var sendMail = $("[data-wiz-mail]", wiz);
    var i = 0;

    // Preselect service from ?service=slug or #service
    try {
      var params = new URLSearchParams(window.location.search);
      var pre = params.get("service");
      if (pre) { var r = wiz.querySelector('input[name="service"][data-slug="' + pre + '"]'); if (r) r.checked = true; }
    } catch (e) { /* ignore */ }

    $$("[data-suggest]", wiz).forEach(function (b) {
      b.addEventListener("click", function () {
        var target = wiz.querySelector(b.getAttribute("data-target"));
        if (target) { target.value = b.getAttribute("data-suggest"); target.dispatchEvent(new Event("input")); target.focus(); }
      });
    });
    var flex = $("[name=flexible]", wiz), date = $("[name=deadline]", wiz);
    if (flex && date) flex.addEventListener("change", function () { date.disabled = flex.checked; if (flex.checked) date.value = ""; });
    if (date) { var d = new Date(); date.min = d.toISOString().slice(0, 10); }

    function val(name) {
      var el = wiz.querySelector('[name="' + name + '"]:checked') || wiz.querySelector('[name="' + name + '"]');
      return el ? (el.value || "").trim() : "";
    }
    function data() {
      var dl = flex && flex.checked ? "Flexible / no fixed deadline" : (val("deadline") ? new Date(val("deadline") + "T00:00:00").toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" }) : "");
      return [
        ["Service", val("service")], ["Level", val("level")], ["Subject", val("subject")], ["Deadline", dl],
        ["Name", val("name")], ["Email", val("email")], ["Phone", val("phone")], ["Details", val("message") || "—"]
      ];
    }
    function message() {
      return "Hello Srijan Research Support! New inquiry:\n" + data().map(function (r) { return "• " + r[0] + ": " + r[1]; }).join("\n");
    }
    function setError(field, on) { var f = field.closest(".field"); if (f) f.classList.toggle("has-error", on); }
    function validate(idx) {
      var step = steps[idx], ok = true, err = $(".step-error", step);
      if (step.dataset.need === "radio") {
        var name = step.dataset.name;
        ok = !!wiz.querySelector('[name="' + name + '"]:checked');
      } else if (step.dataset.need === "fields") {
        $$("[required]", step).forEach(function (f) {
          var good = f.value.trim() !== "" && (!f.checkValidity || f.checkValidity());
          if (f.name === "phone") good = good && f.value.replace(/\D/g, "").length >= 10;
          setError(f, !good);
          if (!good) ok = false;
        });
      } else if (step.dataset.need === "deadline") {
        ok = (flex && flex.checked) || (date && date.value);
      } else if (step.dataset.need === "text") {
        var t = $("input", step); ok = t && t.value.trim().length > 1;
      }
      if (err) err.classList.toggle("show", !ok);
      return ok;
    }
    function render() {
      steps.forEach(function (s, k) { s.classList.toggle("is-active", k === i); });
      var total = steps.length;
      if (bar) bar.style.width = ((i + 1) / total * 100) + "%";
      labels.forEach(function (l, k) { l.classList.toggle("is-current", k === Math.min(i, labels.length - 1)); l.classList.toggle("is-done", k < i); });
      if (back) back.hidden = i === 0;
      if (next) { next.hidden = i === total - 1; next.querySelector(".lbl").textContent = i === total - 2 ? "Review" : "Next"; }
      if (i === total - 1 && review) {
        review.innerHTML = data().map(function (r) {
          return "<div><dt>" + r[0] + "</dt><dd></dd></div>";
        }).join("");
        $$("dd", review).forEach(function (dd, k) { dd.textContent = data()[k][1]; });
        var msg = message();
        if (sendWa) sendWa.href = "https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(msg);
        if (sendMail) sendMail.href = "mailto:" + EMAIL + "?subject=" + encodeURIComponent("Inquiry: " + val("service")) + "&body=" + encodeURIComponent(msg);
      }
    }
    if (next) next.addEventListener("click", function () {
      if (!validate(i)) { var f = steps[i].querySelector(".has-error input, input"); if (f && steps[i].dataset.need === "fields") f.focus(); return; }
      i = Math.min(i + 1, steps.length - 1); render();
      var lg = steps[i].querySelector("legend"); if (lg) { lg.setAttribute("tabindex", "-1"); lg.focus({ preventScroll: true }); }
      wiz.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
    });
    if (back) back.addEventListener("click", function () { i = Math.max(0, i - 1); render(); });
    $$("input", wiz).forEach(function (inp) {
      inp.addEventListener("input", function () { setError(inp, false); var e = inp.closest(".wiz-step") && $(".step-error", inp.closest(".wiz-step")); if (e) e.classList.remove("show"); });
      inp.addEventListener("change", function () { var e = inp.closest(".wiz-step") && $(".step-error", inp.closest(".wiz-step")); if (e) e.classList.remove("show"); });
    });
    wiz.addEventListener("submit", function (e) { e.preventDefault(); if (next && !next.hidden) next.click(); });
    render();
  });
})();
