// Code-Node "Antwort auswerten" (Modus: Run Once for Each Item)
// Liest Claudes Antwort und baut die Freigabe-Mail an den Inhaber.
//   status: 'freigabe' (Entwurf prüfen) | 'manuell' (KI-Problem, Anfrage trotzdem zustellen) | 'spam'
const lead = $('Claude-Anfrage bauen').item.json.lead;
const antwort = $json;
const k = KONFIG.kunde;

let analyse = null;
let problem = '';
if (antwort.error) {
  const meldung = antwort.error.message ?? JSON.stringify(antwort.error);
  problem = `Claude API nicht erreichbar oder Fehler: ${String(meldung).slice(0, 300)}`;
} else if (antwort.stop_reason === 'refusal') {
  problem = 'Claude hat die Bearbeitung abgelehnt (refusal).';
} else if (antwort.stop_reason === 'max_tokens') {
  problem = 'Claudes Antwort wurde abgeschnitten (max_tokens).';
} else {
  const block = (antwort.content ?? []).find((teil) => teil.type === 'text');
  if (!block) {
    problem = 'Keine Textantwort von Claude erhalten.';
  } else {
    try {
      analyse = JSON.parse(block.text);
    } catch (fehler) {
      problem = 'Claudes Antwort war kein gültiges JSON.';
    }
  }
}

if (analyse) {
  const text = (wert) => (typeof wert === 'string' ? wert.trim() : '');
  analyse = {
    kategorie: Object.hasOwn(KATEGORIEN, analyse.kategorie) ? analyse.kategorie : 'sonstiges',
    dringlichkeit: Math.min(5, Math.max(1, Math.round(Number(analyse.dringlichkeit) || 1))),
    zusammenfassung: text(analyse.zusammenfassung),
    kontakt: {
      name: text(analyse.kontakt?.name),
      telefon: text(analyse.kontakt?.telefon),
      ort: text(analyse.kontakt?.ort),
    },
    antwort_entwurf: text(analyse.antwort_entwurf),
    naechster_schritt: text(analyse.naechster_schritt),
    fehlende_infos: Array.isArray(analyse.fehlende_infos) ? analyse.fehlende_infos.map(text).filter(Boolean) : [],
  };
}

const status = problem ? 'manuell' : (analyse.kategorie === 'spam' ? 'spam' : 'freigabe');
const eingang = new Date(lead.eingang);
const ausserhalb = !inGeschaeftszeit(eingang, KONFIG.geschaeftszeiten);
const kontakt = {
  name: lead.name || analyse?.kontakt.name || '',
  email: lead.email,
  telefon: lead.telefon || analyse?.kontakt.telefon || '',
  ort: analyse?.kontakt.ort || '',
};
const anzeigename = kontakt.name || kontakt.email;
const kanal = KANAELE[lead.quelle] ?? lead.quelle;
const zeitpunkt = `${datumZeit(eingang)}${ausserhalb ? ' (ausserhalb der Geschäftszeit)' : ''}`;

let betreff;
if (status === 'manuell') {
  betreff = `[MANUELL PRÜFEN] Neue Anfrage von ${anzeigename}`;
} else {
  const marke = analyse.dringlichkeit >= 4 ? '[DRINGEND] ' : '';
  betreff = `${marke}${KATEGORIEN[analyse.kategorie]}: ${anzeigename} – ${analyse.zusammenfassung}`;
}
betreff = betreff.replace(/\s+/g, ' ').slice(0, 180);

const antwortBetreff = lead.betreff
  ? (/^(re|aw|antw):/i.test(lead.betreff) ? lead.betreff : `Re: ${lead.betreff}`)
  : `Ihre Anfrage bei ${k.firmenname}`;
const fusszeile = `Automatisch erstellt vom KI-Posteingang (${KONFIG.betreiber.name}). `
  + 'Die KI kann sich irren: Bitte jeden Entwurf prüfen, bevor Sie ihn senden.';

// ---- Textfassung ----
const linie = '-'.repeat(64);
const zeilen = [];
if (status === 'manuell') {
  zeilen.push(
    'DIESE ANFRAGE KONNTE NICHT AUTOMATISCH AUSGEWERTET WERDEN.',
    'Bitte selbst lesen und beantworten. Ihr Betreuer ist informiert.',
    `Grund: ${problem}`,
    '',
  );
} else {
  zeilen.push(
    'ANTWORT-ENTWURF (KI-gestützt, bitte prüfen, anpassen und selbst senden)',
    linie,
    analyse.antwort_entwurf,
    linie,
    `So antworten Sie: Auf diese E-Mail antworten, die Antwort geht direkt an ${kontakt.email}.`,
    'Den Entwurf oben einfügen, den Rest löschen.',
    '',
    'EINORDNUNG',
    `Art: ${KATEGORIEN[analyse.kategorie]}    Dringlichkeit: ${analyse.dringlichkeit}/5`,
    `Zusammenfassung: ${analyse.zusammenfassung}`,
    `Nächster Schritt: ${analyse.naechster_schritt}`,
    `Fehlende Angaben: ${analyse.fehlende_infos.length ? analyse.fehlende_infos.join('; ') : 'keine'}`,
    '',
  );
}
zeilen.push(
  'KONTAKT',
  `Name: ${kontakt.name || '-'}`,
  `E-Mail: ${kontakt.email}`,
  `Telefon: ${kontakt.telefon || '-'}`,
  `Ort: ${kontakt.ort || '-'}`,
  `Kanal: ${kanal}${lead.betreff ? ` («${lead.betreff}»)` : ''}`,
  `Eingang: ${zeitpunkt}`,
  '',
  'ORIGINALNACHRICHT',
  lead.nachricht,
  '',
  '--',
  fusszeile,
);
const text = zeilen.join('\n');

// ---- HTML-Fassung ----
const kasten = (titel, inhalt, farbe) => [
  `<div style="margin:0 0 16px;padding:16px;border-radius:4px;background:${farbe};">`,
  `<p style="margin:0 0 8px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#5b6b7c;">${html(titel)}</p>`,
  inhalt,
  '</div>',
].join('');
const zeile = (name, wert) => `<tr><td style="padding:2px 12px 2px 0;color:#5b6b7c;vertical-align:top;">${html(name)}</td><td style="padding:2px 0;">${absatz(wert)}</td></tr>`;

const teile = [];
if (status === 'manuell') {
  teile.push(kasten('Bitte selbst beantworten',
    `<p style="margin:0;"><strong>Diese Anfrage konnte nicht automatisch ausgewertet werden.</strong> Ihr Betreuer ist informiert.</p><p style="margin:8px 0 0;font-size:13px;">Grund: ${html(problem)}</p>`,
    '#fbe3e6'));
} else {
  const mailto = `mailto:${kontakt.email.replace(/[^\w.+@-]/g, '')}?subject=${encodeURIComponent(antwortBetreff)}`
    + `&body=${encodeURIComponent(analyse.antwort_entwurf.replace(/\r?\n/g, '\r\n'))}`;
  const knopf = mailto.length < 1900
    ? `<p style="margin:12px 0 0;"><a href="${html(mailto)}" style="display:inline-block;padding:10px 16px;background:#2b59a6;color:#ffffff;text-decoration:none;border-radius:4px;font-weight:bold;">Antwort im Mailprogramm öffnen</a></p>`
    : '';
  const farbeDringlich = analyse.dringlichkeit >= 4 ? '#c8102e' : '#2b59a6';
  teile.push(
    `<p style="margin:0 0 16px;"><span style="display:inline-block;padding:4px 10px;border:2px solid ${farbeDringlich};color:${farbeDringlich};border-radius:4px;font-weight:bold;">${html(KATEGORIEN[analyse.kategorie])} · Dringlichkeit ${analyse.dringlichkeit}/5</span></p>`,
    `<p style="margin:0 0 16px;font-size:18px;"><strong>${html(analyse.zusammenfassung)}</strong></p>`,
    kasten('Antwort-Entwurf (KI-gestützt, bitte prüfen)', `<p style="margin:0;line-height:1.5;">${absatz(analyse.antwort_entwurf)}</p>${knopf}`, '#fdf6d3'),
    `<table style="border-collapse:collapse;margin:0 0 16px;font-size:14px;">${zeile('Nächster Schritt', analyse.naechster_schritt)}${zeile('Fehlende Angaben', analyse.fehlende_infos.length ? analyse.fehlende_infos.join('; ') : 'keine')}</table>`,
  );
}
teile.push(
  kasten('Kontakt', `<table style="border-collapse:collapse;font-size:14px;">${zeile('Name', kontakt.name || '-')}${zeile('E-Mail', kontakt.email)}${zeile('Telefon', kontakt.telefon || '-')}${zeile('Ort', kontakt.ort || '-')}${zeile('Kanal', kanal + (lead.betreff ? ` («${lead.betreff}»)` : ''))}${zeile('Eingang', zeitpunkt)}</table>`, '#eef2f6'),
  kasten('Originalnachricht', `<p style="margin:0;font-size:14px;line-height:1.5;">${absatz(lead.nachricht)}</p>`, '#f6f8fa'),
);
const htmlText = htmlMail(betreff, teile.join('\n'), fusszeile);

const tokens = {
  ein: Number(antwort.usage?.input_tokens ?? 0) + Number(antwort.usage?.cache_read_input_tokens ?? 0) + Number(antwort.usage?.cache_creation_input_tokens ?? 0),
  aus: Number(antwort.usage?.output_tokens ?? 0),
};

return {
  json: {
    status,
    problem,
    an: k.inhaber_email,
    antwortAn: kontakt.email,
    betreff,
    text,
    html: htmlText,
    // Nur Zahlen und Kategorien, keine Personendaten: Grundlage für den Monatsbericht.
    statistik: {
      eingang: lead.eingang,
      quelle: lead.quelle,
      kategorie: analyse?.kategorie ?? 'unbekannt',
      dringlichkeit: analyse?.dringlichkeit ?? 0,
      ausserhalb,
      tokens_ein: tokens.ein,
      tokens_aus: tokens.aus,
    },
  },
};
