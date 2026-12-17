// Code-Node "Tageslauf" (Modus: Run Once for All Items), läuft jeden Morgen.
// Eingabe: alle Zeilen der Statistik-Tabelle (eine Zeile pro Anfrage, ohne Personendaten).
//  1. Am 1. des Monats: Monatsbericht an den Inhaber und Abrechnung an den Betreiber
//     (verrechenbare Anfragen, Mehranfragen, KI-Kosten, dazu der Bericht des Kunden).
//  2. Kommen seit X Tagen keine Anfragen mehr: Hinweis an den Betreiber
//     (oft ein Zeichen, dass das Formular auf der Website nicht mehr funktioniert).
// Gibt 0 bis 3 Mails zurück; der nächste Node versendet sie.
// Statische Workflow-Daten nur für Merker dieses Laufs (kein anderer Trigger schreibt sie).
const speicher = $getWorkflowStaticData('global');
const zeilen = $input.all().map((eintrag) => eintrag.json).filter((zeile) => zeile && zeile.monat);
const jetzt = new Date();
const heute = zeitTeile(jetzt);
const b = KONFIG.bericht;
const abr = KONFIG.abrechnung;
const k = KONFIG.kunde;
const mails = [];

const leer = () => ({
  total: 0, anfragen: 0, spam: 0, manuell: 0, dringend: 0, ausserhalb: 0,
  kategorien: {}, kanaele: {}, tokens_ein: 0, tokens_aus: 0,
});
const statistik = {};
let letzteAnfrage = null;
for (const zeile of zeilen) {
  const m = statistik[zeile.monat] ?? (statistik[zeile.monat] = leer());
  m.total += 1;
  m.tokens_ein += Number(zeile.tokens_ein) || 0;
  m.tokens_aus += Number(zeile.tokens_aus) || 0;
  if (zeile.status === 'spam') {
    m.spam += 1;
    continue;
  }
  m.anfragen += 1;
  if (zeile.status === 'manuell') m.manuell += 1;
  if (Number(zeile.dringlichkeit) >= 4) m.dringend += 1;
  if (zeile.ausserhalb === true || zeile.ausserhalb === 'true') m.ausserhalb += 1;
  m.kategorien[zeile.kategorie] = (m.kategorien[zeile.kategorie] ?? 0) + 1;
  m.kanaele[zeile.quelle] = (m.kanaele[zeile.quelle] ?? 0) + 1;
  if (!letzteAnfrage || zeile.eingang > letzteAnfrage) letzteAnfrage = zeile.eingang;
}
const kategorie = (schluessel) => KATEGORIEN[schluessel] ?? (schluessel === 'unbekannt' ? 'Nicht ausgewertet (KI-Problem)' : schluessel);
const prozent = (teil, ganz) => (ganz > 0 ? ` (${Math.round((teil / ganz) * 100)} %)` : '');

if ((b.monatsbericht || abr.an_betreiber) && heute.tag === 1) {
  const [jahr, monatNr] = vormonat(heute.jahr, heute.monat);
  const schluessel = monatSchluessel(jahr, monatNr);
  if (speicher.bericht_gesendet !== schluessel) {
    const m = { ...leer(), ...(statistik[schluessel] ?? {}) };
    const [vj, vm] = vormonat(jahr, monatNr);
    const vor = statistik[monatSchluessel(vj, vm)];
    const name = monatName(schluessel);
    const stunden = (m.anfragen * b.minuten_pro_anfrage) / 60;
    const preis = KONFIG.ki.preis_usd_pro_mio_tokens;
    const kostenChf = ((m.tokens_ein * preis.eingabe + m.tokens_aus * preis.ausgabe) / 1e6) * b.usd_chf;
    const kostenZeile = ['KI-Kosten (Schätzung)', `CHF ${zahl(kostenChf, 2)} (${zahl(m.tokens_ein)} Tokens Eingabe, ${zahl(m.tokens_aus)} Ausgabe)`];
    const kategorien = Object.entries(m.kategorien).sort((a, c) => c[1] - a[1]);
    const vergleich = vor
      ? `${m.anfragen - vor.anfragen >= 0 ? '+' : ''}${m.anfragen - vor.anfragen} gegenüber dem Vormonat (${vor.anfragen})`
      : 'kein Vormonat erfasst';

    const uebersicht = [
      ['Anfragen erhalten', `${m.anfragen}`],
      ['davon ausserhalb der Geschäftszeit', `${m.ausserhalb}${prozent(m.ausserhalb, m.anfragen)}`],
      ['davon dringend (Stufe 4–5)', `${m.dringend}`],
      ['Spam automatisch aussortiert', `${m.spam}`],
      ['Manuell zu prüfen (KI-Problem)', `${m.manuell}`],
      ['Vergleich', vergleich],
    ];
    const nutzen = [
      ['Geschätzte Zeitersparnis', `ca. ${zahl(stunden, 1)} Stunden (${m.anfragen} × ${b.minuten_pro_anfrage} Minuten)`],
    ];
    if (b.kosten_anzeigen) nutzen.push(kostenZeile);
    const arten = kategorien.length ? kategorien.map(([kat, n]) => [kategorie(kat), `${n}`]) : [['keine', '-']];
    const kanaele = Object.entries(m.kanaele).map(([kanal, n]) => [KANAELE[kanal] ?? kanal, `${n}`]);
    const warnung = m.anfragen === 0
      ? 'Achtung: In diesem Monat ist keine einzige Anfrage eingegangen. Bitte prüfen Sie, ob das Formular auf Ihrer Website funktioniert.'
      : '';

    const textBlock = (titel, paare) => [titel, ...paare.map(([n, w]) => `  ${n}: ${w}`), ''];
    const tabelle = (paare) => `<table style="border-collapse:collapse;font-size:14px;margin:0 0 16px;">${paare.map(([n, w]) => `<tr><td style="padding:4px 16px 4px 0;color:#5b6b7c;">${html(n)}</td><td style="padding:4px 0;"><strong>${html(w)}</strong></td></tr>`).join('')}</table>`;
    const h2 = (titel) => `<p style="margin:16px 0 4px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#5b6b7c;">${html(titel)}</p>`;
    const fuss = `${KONFIG.betreiber.name} · Dieser Bericht enthält nur Zahlen, keine Kundendaten.`;

    const berichtText = [
      'Guten Tag',
      '',
      `Hier ist der Monatsbericht Ihres KI-Posteingangs für ${name}.`,
      '',
      ...(warnung ? [warnung, ''] : []),
      ...textBlock('ÜBERSICHT', uebersicht),
      ...textBlock('ART DER ANFRAGEN', arten),
      ...textBlock('KANÄLE', kanaele),
      ...textBlock('NUTZEN', nutzen),
      'Datenschutz: Dieser Bericht enthält nur Zahlen, keine Kundendaten.',
      '',
      'Freundliche Grüsse',
      KONFIG.betreiber.name,
    ].join('\n');
    const berichtHtml = [
      `<p style="margin:0 0 4px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#5b6b7c;">Monatsbericht ${html(name)}</p>`,
      `<p style="margin:0 0 16px;font-size:28px;"><strong>${m.anfragen}</strong> Anfragen · ca. <strong>${zahl(stunden, 1)}</strong> Stunden gespart</p>`,
      warnung ? `<p style="margin:0 0 16px;padding:12px;background:#fbe3e6;border-radius:4px;">${html(warnung)}</p>` : '',
      h2('Übersicht'), tabelle(uebersicht),
      h2('Art der Anfragen'), tabelle(arten),
      h2('Kanäle'), tabelle(kanaele),
      h2('Nutzen'), tabelle(nutzen),
    ].join('\n');

    if (b.monatsbericht) {
      mails.push({
        json: {
          art: 'monatsbericht',
          an: k.inhaber_email,
          betreff: `Monatsbericht ${name}: ${m.anfragen} Anfragen, ca. ${zahl(stunden, 1)} Stunden gespart`,
          text: berichtText,
          html: htmlMail(`Monatsbericht ${name}`, berichtHtml, fuss),
        },
      });
    }

    if (abr.an_betreiber) {
      // Verrechnet werden echte Anfragen: Spam und Werbung zählen nicht (so steht es im Angebot).
      const verrechenbar = m.anfragen - (m.kategorien.werbung ?? 0);
      const mehr = Math.max(0, verrechenbar - abr.inklusive_anfragen);
      const abrechnung = [
        ['Verrechenbare Anfragen (ohne Spam und Werbung)', `${verrechenbar}`],
        ['Inklusive im Monatspreis', `${abr.inklusive_anfragen}`],
        ['Mehranfragen', `${mehr} × CHF ${zahl(abr.preis_mehranfrage_chf, 2)} = CHF ${zahl(mehr * abr.preis_mehranfrage_chf, 2)}`],
        kostenZeile,
        ['KI-Kosten pro Anfrage', m.anfragen ? `CHF ${zahl(kostenChf / m.anfragen, 3)}` : '-'],
        ['Manuell zu prüfen (KI-Problem)', `${m.manuell}`],
      ];
      const hinweise = [
        ...(mehr > 0 ? [`Mehranfragen auf der nächsten Rechnung verrechnen: CHF ${zahl(mehr * abr.preis_mehranfrage_chf, 2)}.`] : []),
        ...(m.manuell > 0 ? ['Manuelle Fälle: Ursache in den Hinweis-Mails prüfen (API-Schlüssel, Ausgabenlimit, Modell).'] : []),
        ...(warnung ? ['Keine Anfragen im ganzen Monat: Formular und Weiterleitung beim Kunden prüfen.'] : []),
      ];
      const text = [
        `Kunde: ${k.firmenname} (${k.slug})`,
        `Monat: ${name}`,
        '',
        ...textBlock('ABRECHNUNG', abrechnung),
        ...(hinweise.length ? [...hinweise, ''] : []),
        ...(b.monatsbericht
          ? ['Der Kunde hat diesen Bericht erhalten:', '------------------------------------------------------------', berichtText]
          : ['Der Kunde erhält keinen Monatsbericht (bericht.monatsbericht = false).']),
      ].join('\n');
      const inhalt = [
        `<p style="margin:0 0 16px;font-size:20px;"><strong>${html(k.firmenname)}</strong> · ${html(name)}</p>`,
        h2('Abrechnung'), tabelle(abrechnung),
        hinweise.map((zeile) => `<p style="margin:0 0 8px;padding:8px 12px;background:#fff4d6;border-radius:4px;">${html(zeile)}</p>`).join('\n'),
        b.monatsbericht
          ? `<hr style="border:0;border-top:1px solid #d9dee4;margin:24px 0;"><p style="margin:0 0 12px;color:#5b6b7c;">Der Kunde hat diesen Bericht erhalten:</p>\n${berichtHtml}`
          : '<p style="color:#5b6b7c;">Der Kunde erhält keinen Monatsbericht.</p>',
      ].join('\n');
      mails.push({
        json: {
          art: 'abrechnung',
          an: KONFIG.betreiber.alarm_email,
          betreff: `[ABRECHNUNG] ${k.firmenname}, ${name}: ${verrechenbar} verrechenbar, ${mehr} Mehranfragen, KI CHF ${zahl(kostenChf, 2)}`,
          text,
          html: htmlMail(`Abrechnung ${name}`, inhalt, `${KONFIG.betreiber.name} · Nur für den Betreiber`),
        },
      });
    }
    speicher.bericht_gesendet = schluessel;
  }
}

if (!speicher.erster_lauf) speicher.erster_lauf = jetzt.toISOString();
const stilleSeit = letzteAnfrage ?? speicher.erster_lauf;
if (b.stille_alarm_tage > 0 && speicher.stille_gemeldet_fuer !== stilleSeit) {
  const seit = new Date(stilleSeit);
  const tage = Math.floor((jetzt - seit) / 86400000);
  if (tage >= b.stille_alarm_tage) {
    const text = [
      `Kunde: ${k.firmenname} (${k.slug})`,
      letzteAnfrage
        ? `Letzte Anfrage: ${datumZeit(seit)} (vor ${tage} Tagen)`
        : `Seit dem Start vor ${tage} Tagen ist noch keine Anfrage eingegangen.`,
      '',
      'Mögliche Ursachen:',
      '- Formular auf der Website entfernt oder verändert (z. B. nach einem Relaunch)',
      '- Weiterleitung ins KI-Postfach abgeschaltet',
      '- Saisonal ruhige Zeit (dann ist alles in Ordnung)',
      '',
      'Prüfen: eine Testanfrage über das Formular senden.',
      'Dieser Hinweis kommt erst wieder, wenn nach der nächsten Anfrage erneut Stille herrscht.',
    ].join('\n');
    mails.push({
      json: {
        art: 'stille',
        an: KONFIG.betreiber.alarm_email,
        betreff: `[HINWEIS] ${k.firmenname}: seit ${tage} Tagen keine Anfrage`,
        text,
        html: htmlMail('Keine Anfragen', `<p style="margin:0;line-height:1.5;">${absatz(text)}</p>`, `${KONFIG.betreiber.name} · Betriebshinweis`),
      },
    });
    speicher.stille_gemeldet_fuer = stilleSeit;
  }
}

return mails;
