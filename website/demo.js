// Demo (vorbereitete Beispiele im echten Format der Freigabe-Mail) und Kontaktformular.
// Kategorien, Betreff und Etikett wie in automation/n8n/src/gemeinsam.js und antwort_auswerten.js.
// Die Entwürfe folgen den Regeln des Prompts und den Fakten von automation/kunden/beispiel.
(() => {
  "use strict";

  const KATEGORIEN = {
    angebotsanfrage: "Angebotsanfrage",
    terminwunsch: "Terminwunsch",
    notfall: "Notfall",
    reklamation: "Reklamation",
    frage: "Frage",
    bewerbung: "Bewerbung",
    werbung: "Werbung/Lieferant",
    spam: "Spam",
    sonstiges: "Sonstiges",
  };

  const BEISPIELE = [
    {
      titel: "Heizung ausgefallen",
      von: "Erika Muster",
      zeit: "Mo, 06:42",
      kanal: "Website-Formular",
      text: "Guten Morgen, unsere Heizung ist seit heute Nacht komplett aus und es wird kalt im Haus. Wir haben ein kleines Kind. Können Sie heute noch jemanden schicken? Wir wohnen in Zürich-Oerlikon.",
      analyse: {
        kategorie: "notfall",
        dringlichkeit: 5,
        zusammenfassung: "Heizung seit der Nacht aus, kleines Kind im Haus",
        naechster_schritt: "Heute Vormittag zurückrufen und Einsatz planen.",
        fehlende_infos: ["genaue Adresse", "Heizungsmodell"],
        antwort_entwurf:
          "Guten Morgen Frau Muster\n\nDanke für Ihre Nachricht. Ein Heizungsausfall mit kleinem Kind hat bei uns Vorrang, wir melden uns heute so rasch wie möglich bei Ihnen.\n\nDamit unser Monteur passend vorbereitet ist, senden Sie uns bitte Ihre genaue Adresse und, falls zur Hand, Hersteller und Modell der Heizung (steht meist auf dem Typenschild).\n\nFreundliche Grüsse\nMusterfirma Haustechnik GmbH",
      },
    },
    {
      titel: "Offerte Badsanierung",
      von: "Thomas Brunner",
      zeit: "So, 21:15",
      kanal: "E-Mail",
      text: "Grüezi, wir möchten unser Bad (ca. 8 m²) renovieren lassen: bodenebene Dusche statt Badewanne, neue Plättli, neues WC. Was würde das ungefähr kosten und wann hätten Sie Zeit? Gerne im Frühling.",
      analyse: {
        kategorie: "angebotsanfrage",
        dringlichkeit: 2,
        zusammenfassung: "Offerte für Badsanierung, ca. 8 m², Umsetzung im Frühling",
        naechster_schritt: "Besichtigung vorschlagen, danach Offerte erstellen.",
        fehlende_infos: ["Adresse", "Fotos vom Bad", "Stockwerk und Zugang"],
        antwort_entwurf:
          "Guten Tag Herr Brunner\n\nVielen Dank für Ihre Anfrage zur Badsanierung. Für eine verlässliche Offerte schauen wir uns Ihr Bad gerne vor Ort an. Besichtigung und Offerte sind kostenlos.\n\nSenden Sie uns dafür bitte Ihre Adresse und ein paar Fotos vom jetzigen Bad. Dann melden wir uns mit Terminvorschlägen für die Besichtigung.\n\nFreundliche Grüsse\nMusterfirma Haustechnik GmbH",
      },
    },
    {
      titel: "Letzte Mahnung: Domain",
      von: "Domain-Service",
      zeit: "Di, 03:10",
      kanal: "E-Mail",
      text: "LETZTE MAHNUNG: Ihre Domain läuft heute ab. Zahlen Sie CHF 389.– innert 24 Stunden über den Link unten, sonst wird Ihre Website gelöscht.",
      analyse: { kategorie: "spam", dringlichkeit: 1 },
    },
  ];

  const $ = (id) => document.getElementById(id);
  const eingang = $("eingang");
  const knopf = $("einordnen");
  const bewegung = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let aktiv = 0;
  let zeitgeber = 0;

  const abspielen = (el, klasse) => {
    if (!bewegung) return;
    el.classList.remove(klasse);
    void el.offsetWidth; // Animation neu starten
    el.classList.add(klasse);
  };

  function zeige(index) {
    clearTimeout(zeitgeber);
    aktiv = index;
    const b = BEISPIELE[index];
    eingang.querySelectorAll(".brief").forEach((el, i) => {
      el.setAttribute("aria-checked", String(i === index));
      el.tabIndex = i === index ? 0 : -1;
    });
    $("zettel-von").textContent = b.von;
    $("zettel-zeit").textContent = b.zeit;
    $("zettel-kanal").textContent = b.kanal;
    $("zettel-text").textContent = b.text;
    $("stempel").hidden = true;
    $("leer").hidden = false;
    $("mail").hidden = true;
    $("spamnotiz").hidden = true;
    $("oeffnen").disabled = false;
    $("oeffnen-info").hidden = true;
    knopf.disabled = false;
    knopf.textContent = "Anfrage einordnen";
  }

  function einordnen() {
    clearTimeout(zeitgeber);
    const b = BEISPIELE[aktiv];
    const a = b.analyse;
    const name = KATEGORIEN[a.kategorie] || a.kategorie;
    const art = a.kategorie === "spam" ? "spam" : a.dringlichkeit >= 4 ? "dringend" : "normal";

    const stempel = $("stempel");
    $("stempel-kat").textContent = name;
    $("stempel-dring").textContent = art === "spam" ? "aussortiert" : `Dringlichkeit ${a.dringlichkeit} von 5`;
    stempel.dataset.art = art;
    stempel.classList.toggle("lang", name.length > 10);
    stempel.hidden = false;
    abspielen(stempel, "auf");
    knopf.disabled = true;
    knopf.textContent = "Eingeordnet";
    $("leer").hidden = true;

    if (art === "spam") {
      $("spamnotiz").hidden = false;
      abspielen($("spamnotiz"), "auf");
      return;
    }
    // Betreff und Etikett genau wie in antwort_auswerten.js
    $("mail-betreff").textContent = `${art === "dringend" ? "[DRINGEND] " : ""}${name}: ${b.von} – ${a.zusammenfassung}`;
    const etikett = $("mail-etikett");
    etikett.textContent = `${name} · Dringlichkeit ${a.dringlichkeit}/5`;
    etikett.dataset.art = art;
    $("mail-zusammenfassung").textContent = a.zusammenfassung;
    $("entwurf-text").textContent = a.antwort_entwurf;
    $("mail-schritt").textContent = a.naechster_schritt;
    $("mail-fehlt").textContent = a.fehlende_infos.length ? a.fehlende_infos.join("; ") : "keine";
    $("mail").hidden = false;
    abspielen($("mail"), "auf");
  }

  BEISPIELE.forEach((b, i) => {
    const el = document.createElement("button");
    el.type = "button";
    el.className = "brief";
    el.setAttribute("role", "radio");
    el.innerHTML = '<span class="brief-zeile"><b></b><span class="zeit"></span></span><span class="brief-titel"></span><span class="kanal"></span>';
    el.querySelector("b").textContent = b.von;
    el.querySelector(".zeit").textContent = b.zeit;
    el.querySelector(".brief-titel").textContent = b.titel;
    el.querySelector(".kanal").textContent = b.kanal;
    el.addEventListener("click", () => zeige(i));
    el.addEventListener("keydown", (e) => {
      const weiter = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
      if (!weiter) return;
      e.preventDefault();
      const n = (aktiv + weiter + BEISPIELE.length) % BEISPIELE.length;
      zeige(n);
      eingang.children[n].focus();
    });
    eingang.appendChild(el);
  });

  knopf.addEventListener("click", einordnen);
  $("oeffnen").addEventListener("click", () => {
    $("oeffnen").disabled = true;
    $("oeffnen-info").hidden = false;
  });

  // Beim Laden einmal vorführen: Die erste Anfrage wird gestempelt.
  zeige(0);
  if (bewegung) zeitgeber = setTimeout(einordnen, 700);
  else einordnen();

  // ---- Kontaktformular -> n8n-Webhook ------------------------------------
  const form = $("formular");
  const status = $("status");
  const melde = (text, art) => { status.textContent = text; status.dataset.art = art; };

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const felder = ["f-name", "f-email", "f-nachricht", "f-einwilligung"].map($);
    let erstesProblem = null;
    for (const f of felder) {
      const ok = f.checkValidity();
      f.setAttribute("aria-invalid", String(!ok));
      if (!ok && !erstesProblem) erstesProblem = f;
    }
    if (erstesProblem) {
      const namen = { "f-name": "Name", "f-email": "eine gültige E-Mail-Adresse", "f-nachricht": "Ihre Frage", "f-einwilligung": "die Einwilligung" };
      melde(`Bitte ergänzen Sie ${namen[erstesProblem.id]}.`, "fehler");
      erstesProblem.focus();
      return;
    }

    const url = (window.ANFRAGEKLAR || {}).WEBHOOK_URL;
    if (!url) {
      melde("Das Formular ist noch nicht verbunden (WEBHOOK_URL in config.js fehlt).", "fehler");
      return;
    }

    const senden = $("senden");
    senden.disabled = true;
    melde("Wird gesendet …", "");
    try {
      // form-urlencoded = einfache Anfrage ohne CORS-Preflight
      const antwort = await fetch(url, { method: "POST", body: new URLSearchParams(new FormData(form)) });
      const daten = await antwort.json().catch(() => ({}));
      if (antwort.ok) {
        form.reset();
        felder.forEach((f) => f.removeAttribute("aria-invalid"));
        melde("Anfrage gesendet. Wir melden uns innerhalb eines Werktags.", "ok");
      } else {
        melde(`Nicht gesendet: ${(daten.fehler || ["Serverfehler"]).join(", ")}. Bitte prüfen und erneut senden.`, "fehler");
      }
    } catch {
      melde("Nicht gesendet: keine Verbindung zum Server. Bitte später erneut versuchen.", "fehler");
    } finally {
      senden.disabled = false;
    }
  });
})();
