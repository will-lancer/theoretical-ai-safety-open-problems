// Math, copy buttons, the proof-format switch, and the problem filters.
// Every page works without this file: all problems and prompts are in the HTML.

(function () {
  "use strict";

  // Math. The build leaves the LaTeX source as the element's text.
  function renderMath() {
    if (!window.katex) return;
    document.querySelectorAll(".math:not([data-done])").forEach(function (el) {
      var source = el.textContent;
      try {
        window.katex.render(source, el, {
          displayMode: el.dataset.math === "block",
          throwOnError: false,
        });
        el.setAttribute("data-done", "");
        el.setAttribute("title", source);
      } catch (error) {
        /* leave the source as it is */
      }
    });
  }

  // Copy buttons.
  function copy(text, button) {
    var done = function () {
      var label = button.textContent;
      button.textContent = "Copied";
      setTimeout(function () {
        button.textContent = label;
      }, 1400);
    };
    // The older way, for pages where the clipboard API is missing or refuses.
    var fallback = function () {
      var area = document.createElement("textarea");
      area.value = text;
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      var ok = false;
      try {
        ok = document.execCommand("copy");
      } catch (error) {
        ok = false;
      }
      area.remove();
      if (ok) done();
      else button.textContent = "Select and copy";
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done, fallback);
    } else {
      fallback();
    }
  }

  function setUpCopy() {
    document.querySelectorAll("[data-copy]").forEach(function (button) {
      button.addEventListener("click", function () {
        copy(document.getElementById(button.dataset.copy).textContent, button);
      });
    });
    var promptButton = document.querySelector("[data-copy-prompt]");
    if (promptButton) {
      promptButton.addEventListener("click", function () {
        copy(document.querySelector("[data-prompt]:not([hidden])").textContent, promptButton);
      });
    }
  }

  // Proof-format switch on a problem page.
  function setUpModes() {
    var buttons = document.querySelectorAll(".mode");
    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        buttons.forEach(function (other) {
          other.setAttribute("aria-pressed", String(other === button));
        });
        document.querySelectorAll("[data-prompt]").forEach(function (pre) {
          pre.hidden = pre.dataset.prompt !== button.dataset.mode;
        });
      });
    });
  }

  // Filters on the home page. Options in one group are alternatives; the
  // groups combine. The choice is kept in the address so it can be shared.
  // Matches are shown a page at a time.
  function setUpFilters() {
    var form = document.getElementById("filters");
    if (!form) return;
    var PAGE = 50;
    var list = document.getElementById("list");
    var items = Array.prototype.slice.call(list.children);
    // A fresh random order on every load; sorting happens only when chosen.
    items.forEach(function (item) {
      item.dataset.rand = String(Math.random());
    });
    var count = document.getElementById("count");
    var empty = document.getElementById("empty");
    var sort = document.getElementById("sort");
    var more = document.getElementById("more");
    var limit = PAGE;
    var matches = [];

    // Groups of checkboxes, and menus that pick one value.
    var groups = [];
    form.querySelectorAll('input[type="checkbox"]').forEach(function (input) {
      if (groups.indexOf(input.name) === -1) groups.push(input.name);
    });
    var menus = Array.prototype.slice.call(form.querySelectorAll("select"));

    function chosen(name) {
      return Array.prototype.slice
        .call(form.querySelectorAll('input[name="' + name + '"]:checked'))
        .map(function (input) {
          return input.value;
        });
    }

    function readAddress() {
      var params = new URLSearchParams(location.search);
      groups.forEach(function (name) {
        var values = (params.get(name) || "").split(",");
        form.querySelectorAll('input[name="' + name + '"]').forEach(function (input) {
          input.checked = values.indexOf(input.value) !== -1;
        });
      });
      menus.forEach(function (menu) {
        menu.value = params.get(menu.name) || "";
        if (menu.selectedIndex === -1) menu.value = "";
      });
      form.elements.q.value = params.get("q") || "";
      if (params.get("sort")) sort.value = params.get("sort");
      if (sort.selectedIndex === -1) sort.selectedIndex = 0;
    }

    function writeAddress() {
      var params = new URLSearchParams();
      groups.forEach(function (name) {
        var values = chosen(name);
        if (values.length) params.set(name, values.join(","));
      });
      menus.forEach(function (menu) {
        if (menu.value) params.set(menu.name, menu.value);
      });
      if (form.elements.q.value.trim()) params.set("q", form.elements.q.value.trim());
      if (sort.selectedIndex > 0) params.set("sort", sort.value);
      var query = params.toString().replace(/%2C/g, ",");
      history.replaceState(null, "", location.pathname + (query ? "?" + query : "") + location.hash);
    }

    function number(n) {
      return String(n).replace(/\B(?=(\d{3})+$)/g, ",");
    }

    // Show the first `limit` matches and say how many there are.
    function page() {
      matches.forEach(function (item, index) {
        item.hidden = index >= limit;
      });
      var left = matches.length - limit;
      more.hidden = left <= 0;
      if (left > 0) {
        more.textContent = "Show " + Math.min(PAGE, left) + " more (" + number(left) + " left)";
      }
      count.textContent =
        matches.length === items.length
          ? number(items.length) + " problems"
          : number(matches.length) + " of " + number(items.length) + " problems";
      empty.hidden = matches.length !== 0;
    }

    function apply() {
      var picks = {};
      groups.forEach(function (name) {
        picks[name] = chosen(name);
      });
      var words = form.elements.q.value.toLowerCase().split(/\s+/).filter(Boolean);
      var key = sort.value.replace("-", "");
      var sign = sort.value.charAt(0) === "-" ? -1 : 1;

      matches = items.filter(function (item) {
        var ok =
          groups.every(function (name) {
            return !picks[name].length || picks[name].indexOf(item.dataset[name]) !== -1;
          }) &&
          menus.every(function (menu) {
            return !menu.value || item.dataset[menu.name] === menu.value;
          }) &&
          words.every(function (word) {
            return item.dataset.search.indexOf(word) !== -1;
          });
        if (!ok) item.hidden = true;
        return ok;
      });
      matches.sort(function (a, b) {
        var x = a.dataset[key];
        var y = b.dataset[key];
        if (!key) return Number(a.dataset.rand) - Number(b.dataset.rand);
        var order = key === "difficulty" ? Number(x) - Number(y) : x.localeCompare(y);
        return sign * order || a.dataset.title.localeCompare(b.dataset.title);
      });
      matches.forEach(function (item) {
        list.appendChild(item);
      });
      limit = PAGE;
      page();
    }

    function changed() {
      apply();
      writeAddress();
    }

    readAddress();
    apply();
    form.addEventListener("input", changed);
    form.addEventListener("change", changed);
    sort.addEventListener("change", changed);
    form.addEventListener("reset", function () {
      setTimeout(changed, 0);
    });
    form.addEventListener("submit", function (event) {
      event.preventDefault();
    });
    more.addEventListener("click", function () {
      limit += PAGE;
      page();
    });

    // A tier tile sets the difficulty filter without reloading the page.
    document.querySelectorAll(".tile[data-tier]").forEach(function (tile) {
      tile.addEventListener("click", function (event) {
        event.preventDefault();
        form.querySelectorAll('input[name="difficulty"]').forEach(function (input) {
          input.checked = input.value === tile.dataset.tier;
        });
        changed();
        document.getElementById("problems").scrollIntoView();
      });
    });
  }

  function start() {
    renderMath();
    setUpCopy();
    setUpModes();
    setUpFilters();
  }

  if (document.readyState === "complete") start();
  else window.addEventListener("load", start);
})();
