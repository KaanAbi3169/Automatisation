// ---- Gemeinsame Hilfsfunktionen (der Build kopiert sie in jeden Code-Node) ----
const ZEITZONE = 'Europe/Zurich';
const WOCHENTAGE = { Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6, Sun: 7 };
const MONATSNAMEN = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli',
  'August', 'September', 'Oktober', 'November', 'Dezember'];
const KATEGORIEN = {
  angebotsanfrage: 'Angebotsanfrage',
  terminwunsch: 'Terminwunsch',
  notfall: 'Notfall',
  reklamation: 'Reklamation',
  frage: 'Frage',
  bewerbung: 'Bewerbung',
  werbung: 'Werbung/Lieferant',
  spam: 'Spam',
  sonstiges: 'Sonstiges',
};
const KANAELE = { formular: 'Website-Formular', email: 'E-Mail' };

// Datum in Schweizer Ortszeit zerlegen (Sommer-/Winterzeit inklusive).
function zeitTeile(datum) {
  const teile = {};
  const format = new Intl.DateTimeFormat('en-US', {
    timeZone: ZEITZONE, year: 'numeric', month: 'numeric', day: 'numeric',
    hour: 'numeric', minute: 'numeric', weekday: 'short', hourCycle: 'h23',
  });
  for (const teil of format.formatToParts(datum)) teile[teil.type] = teil.value;
  return {
    jahr: Number(teile.year), monat: Number(teile.month), tag: Number(teile.day),
    stunde: Number(teile.hour), minute: Number(teile.minute), wochentag: WOCHENTAGE[teile.weekday],
  };
}

function monatSchluessel(jahr, monat) {
  return `${jahr}-${String(monat).padStart(2, '0')}`;
}

function vormonat(jahr, monat) {
  return monat === 1 ? [jahr - 1, 12] : [jahr, monat - 1];
}

function monatName(schluessel) {
  const [jahr, monat] = schluessel.split('-').map(Number);
  return `${MONATSNAMEN[monat - 1]} ${jahr}`;
}

function datumZeit(datum) {
  return new Intl.DateTimeFormat('de-CH', { timeZone: ZEITZONE, dateStyle: 'medium', timeStyle: 'short' }).format(datum);
}

function zahl(wert, stellen = 0) {
  return new Intl.NumberFormat('de-CH', { minimumFractionDigits: stellen, maximumFractionDigits: stellen }).format(wert);
}

function inGeschaeftszeit(datum, zeiten) {
  if (!zeiten) return true;
  const z = zeitTeile(datum);
  if (!zeiten.tage.includes(z.wochentag)) return false;
  const minuten = (hhmm) => { const [h, m] = hhmm.split(':').map(Number); return h * 60 + m; };
  const jetzt = z.stunde * 60 + z.minute;
  return jetzt >= minuten(zeiten.von) && jetzt < minuten(zeiten.bis);
}

// Text sicher in HTML einsetzen (Kundentext kann beliebige Zeichen enthalten).
function html(text) {
  const ersatz = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  return String(text ?? '').replace(/[&<>"']/g, (zeichen) => ersatz[zeichen]);
}

function absatz(text) {
  return html(text).replace(/\r?\n/g, '<br>');
}

// Rahmen fuer alle HTML-Mails: schlicht, gut lesbar, auch in Outlook.
function htmlMail(titel, inhalt, fusszeile) {
  return [
    '<!DOCTYPE html><html lang="de-CH"><head><meta charset="utf-8">',
    `<title>${html(titel)}</title></head>`,
    '<body style="margin:0;padding:24px;background:#e9edf1;font-family:Arial,Helvetica,sans-serif;color:#1b2a3b;">',
    '<div style="max-width:640px;margin:0 auto;background:#ffffff;border:1px solid #c9d2db;border-radius:6px;padding:24px;">',
    inhalt,
    `<p style="margin:24px 0 0;font-size:12px;color:#5b6b7c;">${absatz(fusszeile)}</p>`,
    '</div></body></html>',
  ].join('\n');
}
// ---- Ende gemeinsame Hilfsfunktionen ----
