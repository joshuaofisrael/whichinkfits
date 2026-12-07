(function () {
  var KEY = "wif-consent";
  var banner = document.getElementById("consent-banner");

  function gtag() {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(arguments);
  }
  if (typeof window.gtag !== "function") window.gtag = gtag;

  function hide() {
    if (!banner) return;
    var back = document.getElementById("cookie-settings");
    banner.hidden = true;
    if (back && banner.contains(document.activeElement)) back.focus();
  }

  function choose(value) {
    try { localStorage.setItem(KEY, value); } catch (e) {}
    if (value === "denied") {
      window.gtag("consent", "update", { analytics_storage: "denied" });
    } else if (value === "granted") {
      window.gtag("consent", "update", { analytics_storage: "granted" });
    }
    hide();
  }

  function openBanner() {
    if (!banner) return;
    banner.hidden = false;
    var accept = document.getElementById("consent-accept");
    if (accept) accept.focus();
  }

  var saved = "";
  try { saved = localStorage.getItem(KEY) || ""; } catch (e) {}
  if (!saved && banner) banner.hidden = false;

  var acceptBtn = document.getElementById("consent-accept");
  var rejectBtn = document.getElementById("consent-reject");
  if (acceptBtn) acceptBtn.addEventListener("click", function () { choose("granted"); });
  if (rejectBtn) rejectBtn.addEventListener("click", function () { choose("denied"); });
  var settings = document.getElementById("cookie-settings");
  if (settings) settings.addEventListener("click", function (e) {
    e.preventDefault();
    openBanner();
  });
})();
