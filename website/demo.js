// Demo (vorbereitete Beispiele im echten Ausgabeformat des Workflows) + Kontaktformular.
(() => {
  "use strict";

  const BEISPIELE = [
    {
      titel: "Heizung ausgefallen",
      von: "Erika Muster",
      zeit: "Mo, 06:42",
      text: "Guten Morgen, unsere Heizung ist seit heute Nacht komplett aus und es wird kalt im Haus. Wir haben ein kleines Kind. Können Sie heute noch jemanden schicken? Wir wohnen in Zürich-Oerlikon.",
      analyse: {
        kategorie: "notfall",
        dringlichkeit: 5,
        naechster_schritt: "Heute Vormittag zurückrufen und Notdienst einplanen.",
        fehlende_infos: ["genaue Adresse", "Heizungsmodell"],
        antwort_entwurf:
          "Guten Morgen Frau Muster,\n\ndanke für Ihre Nachricht – ein Heizungsausfall mit kleinem Kind hat bei uns Vorrang. Wir rufen Sie heute Vormittag an, um einen Termin abzustimmen.\n\nDamit unser Monteur passend vorbereitet ist: Senden Sie uns bitte Ihre genaue Adresse und, falls zur Hand, Hersteller und Modell der Heizung (steht meist auf dem Typenschild).\n\nMit freundlichen Grüssen\nMusterfirma GmbH",
      },
    },
    {
      titel: "Angebot Badsanierung",
      von: "Thomas Becker",
      zeit: "So, 21:15",
      text: "Hallo, wir möchten unser Bad (ca. 8 m²) renovieren lassen: bodengleiche Dusche statt Wanne, neue Fliesen, neues WC. Was würde das ungefähr kosten und wann hätten Sie Zeit? Gerne im Frühjahr.",
      analyse: {
        kategorie: "angebotsanfrage",
        dringlichkeit: 2,
        naechster_schritt: "Vor-Ort-Termin für Aufmass vorschlagen, danach Angebot.",
        fehlende_infos: ["Adresse", "Fotos vom Bad", "Etage / Zugang"],
        antwort_entwurf:
          "Hallo Herr Becker,\n\nvielen Dank für Ihre Anfrage zur Badsanierung. Für ein verlässliches Angebot schauen wir uns das Bad gerne vor Ort an und nehmen Mass.\n\nSchicken Sie uns dafür bitte Ihre Adresse und ein paar Fotos vom jetzigen Bad. Dann melden wir uns mit Terminvorschlägen für die Besichtigung.\n\nMit freundlichen Grüssen\nMusterfirma GmbH",
      },
    },
    {
      titel: "SEO-Angebot",
      von: "Growth Agency",
      zeit: "Di, 03:10",
      text: "Sehr geehrte Damen und Herren, wir bringen Ihre Website garantiert auf Platz 1 bei Google! Nur heute 70 % Rabatt auf unser Premium-Paket. Antworten Sie jetzt für ein kostenloses Audit.",
      analyse: {
        kategorie: "spam",
        dringlichkeit: 1,
        naechster_schritt: "Keine Antwort nötig – wird aussortiert.",
        fehlende_infos: [],
        antwort_entwurf: "(Kein Entwurf – Werbung wird nicht an Sie weitergeleitet.)",
      },
    },
  ];

  const KATEGORIE = {
    notfall: "Notfall",
    angebotsanfrage: "Angebot",
    terminwunsch: "Termin",
    reklamation: "Reklamation",
    frage: "Frage",
    spam: "Werbung",
    sonstiges: "Sonstiges",
  };

  const $ = (id) => document.getElementById(id);
  const stapel = document.querySelector(".stapel");
  const knopf = $("einordnen");
  let aktiv = 0;

  function zeige(index) {
    aktiv = index;
    const b = BEISPIELE[index];
    stapel.querySelectorAll(".stapel-eintrag").forEach((el, i) => {
      el.setAttribute("aria-checked", String(i === index));
      el.tabIndex = i === index ? 0 : -1;
    });
    $("zettel-von").textContent = b.von;
    $("zettel-zeit").textContent = b.zeit;
    $("zettel-text").textContent = b.text;
    $("stempel").hidden = true;
    $("stempel").classList.remove("auf");
    $("entwurf").hidden = true;
    $("freigegeben").hidden = true;
    $("freigeben").disabled = false;
    knopf.disabled = false;
    knopf.textContent = "Anfrage einordnen";
  }

  function einordnen() {
    const a = BEISPIELE[aktiv].analyse;
    const stempel = $("stempel");
    $("stempel-kat").textContent = KATEGORIE[a.kategorie] || a.kategorie;
    $("stempel-dring").textContent = `Dringlichkeit ${a.dringlichkeit} von 5`;
    stempel.dataset.dringend = String(a.dringlichkeit >= 4);
    stempel.hidden = false;
    void stempel.offsetWidth; // Animation neu starten
    stempel.classList.add("auf");
    knopf.disabled = true;
    knopf.textContent = "Eingeordnet";

    if (a.kategorie === "spam") {
      $("entwurf").hidden = true;
      return;
    }
    const pegel = $("pegel");
    pegel.innerHTML = "";
    pegel.dataset.stufe = a.dringlichkeit;
    pegel.setAttribute("aria-label", `${a.dringlichkeit} von 5`);
    for (let i = 1; i <= 5; i++) {
      const s = document.createElement("i");
      if (i <= a.dringlichkeit) s.className = "an";
      pegel.appendChild(s);
    }
    $("empfehlung").textContent = a.naechster_schritt;
    $("fehlt").textContent = a.fehlende_infos.length ? a.fehlende_infos.join(", ") : "nichts";
    $("entwurf-text").textContent = a.antwort_entwurf;
    const entwurf = $("entwurf");
    entwurf.hidden = false;
    entwurf.classList.remove("auf");
    void entwurf.offsetWidth;
    entwurf.classList.add("auf");
  }

  BEISPIELE.forEach((b, i) => {
    const el = document.createElement("button");
    el.type = "button";
    el.className = "stapel-eintrag";
    el.setAttribute("role", "radio");
    el.innerHTML = "<strong></strong><span></span>";
    el.querySelector("strong").textContent = b.titel;
    el.querySelector("span").textContent = `${b.von}, ${b.zeit}`;
    el.addEventListener("click", () => zeige(i));
    el.addEventListener("keydown", (e) => {
      const weiter = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
      if (!weiter) return;
      e.preventDefault();
      const n = (aktiv + weiter + BEISPIELE.length) % BEISPIELE.length;
      zeige(n);
      stapel.children[n].focus();
    });
    stapel.appendChild(el);
  });

  knopf.addEventListener("click", einordnen);
  $("freigeben").addEventListener("click", () => {
    $("freigeben").disabled = true;
    $("freigegeben").hidden = false;
  });
  zeige(0);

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
