(function () {
  "use strict";
  var folge = JSON.parse(document.getElementById("folge").textContent);
  var buehne = document.getElementById("buehne");
  var bild = buehne.querySelector("img");
  var titel = buehne.querySelector(".buehne__titel");
  var satz = buehne.querySelector(".buehne__satz");
  var zahl = buehne.querySelector(".buehne__zahl");
  var jetzt = 0;

  function zeige(i) {
    jetzt = Math.max(0, Math.min(folge.length - 1, i));
    var f = folge[jetzt];
    bild.src = f.src;
    bild.alt = f.alt;
    titel.textContent = (f.sz || "Prolog") + " · " + f.titel;
    satz.textContent = f.text;
    satz.hidden = !f.text;
    zahl.textContent = (jetzt + 1) + " / " + folge.length;
    buehne.querySelector('[data-weg="-1"]').disabled = jetzt === 0;
    buehne.querySelector('[data-weg="1"]').disabled = jetzt === folge.length - 1;
    if (folge[jetzt + 1]) { new Image().src = folge[jetzt + 1].src; }
  }

  function oeffne(i) {
    if (film) { film.pause(); }
    zeige(i);
    buehne.showModal();
  }

  var film = document.querySelector("#film video");

  document.addEventListener("click", function (e) {
    var z = e.target.closest("[data-zeit]");
    if (z && film) {
      e.preventDefault();
      if (z.tagName !== "A" || film.ended) { film.currentTime = Number(z.dataset.zeit); }
      film.scrollIntoView({ block: "center" });
      film.focus({ preventScroll: true });
      film.play().catch(function () {});
      return;
    }
    var k = e.target.closest("[data-bild], [data-zeigen], [data-weg], [data-zu]");
    if (!k) { if (e.target === bild) { zeige(jetzt + 1); } return; }
    if (k.hasAttribute("data-zu")) { buehne.close(); }
    else if (k.dataset.weg) { zeige(jetzt + Number(k.dataset.weg)); }
    else { oeffne(k.dataset.bild ? folge.findIndex(function (f) { return f.n === k.dataset.bild; }) : 0); }
  });

  buehne.addEventListener("keydown", function (e) {
    if (e.key === "ArrowRight" || (e.key === " " && !e.target.closest("button")) || e.key === "PageDown") { e.preventDefault(); zeige(jetzt + 1); }
    if (e.key === "ArrowLeft" || e.key === "PageUp") { e.preventDefault(); zeige(jetzt - 1); }
  });
})();
