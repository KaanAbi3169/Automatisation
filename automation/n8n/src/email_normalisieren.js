// Code-Node "E-Mail normalisieren" (Modus: Run Once for Each Item)
// Macht aus einer E-Mail (IMAP-Trigger, Format "simple") eine Anfrage im selben
// Format wie das Website-Formular. Automatische Mails werden aussortiert.
const MAX_LAENGE = 5000;

const kopf = $json.metadata ?? {};
const eingang = new Date().toISOString();

// Kodierte Kopfzeilen (=?utf-8?Q?...?=) lesbar machen, falls noch nicht geschehen.
function mimeDekodieren(wert) {
  const roh = String(wert ?? '').replace(/(\?=)\s+(=\?)/g, '$1$2');
  return roh.replace(/=\?([^?]+)\?([bq])\?([^?]*)\?=/gi, (ganz, zeichensatz, art, inhalt) => {
    try {
      const bytes = art.toLowerCase() === 'b'
        ? Buffer.from(inhalt, 'base64')
        : Buffer.from(inhalt.replace(/_/g, ' ').replace(/=([0-9a-f]{2})/gi, (_, hex) => String.fromCharCode(parseInt(hex, 16))), 'latin1');
      return /utf-?8/i.test(zeichensatz) ? bytes.toString('utf8') : bytes.toString('latin1');
    } catch (fehler) {
      return ganz;
    }
  });
}

// "Erika Muster <erika@example.ch>" -> { name, email }
function adresse(wert) {
  const text = mimeDekodieren(wert).trim();
  const winkel = text.match(/^(.*)<\s*([^<>\s]+@[^<>\s]+)\s*>\s*$/);
  if (winkel) return { name: winkel[1].trim().replace(/^"(.*)"$/, '$1').trim(), email: winkel[2].toLowerCase() };
  const nur = text.match(/[^\s<>"]+@[^\s<>"]+\.[^\s<>"]+/);
  return { name: '', email: nur ? nur[0].toLowerCase() : '' };
}

const ENTITAETEN = {
  nbsp: ' ', amp: '&', lt: '<', gt: '>', quot: '"', apos: "'",
  auml: 'ä', ouml: 'ö', uuml: 'ü', Auml: 'Ä', Ouml: 'Ö', Uuml: 'Ü', szlig: 'ss',
  eacute: 'é', egrave: 'è', ecirc: 'ê', agrave: 'à', acirc: 'â', ccedil: 'ç', ocirc: 'ô', icirc: 'î', ugrave: 'ù',
  Eacute: 'É', Egrave: 'È', Agrave: 'À', laquo: '«', raquo: '»', ndash: '–', mdash: '—', hellip: '…', euro: '€', rsquo: '’', lsquo: '‘',
};

function htmlZuText(inhalt) {
  return String(inhalt ?? '')
    .replace(/<(script|style)[\s\S]*?<\/\1>/gi, ' ')
    .replace(/<br\s*\/?>/gi, '\n')
    .replace(/<\/(p|div|li|tr|h[1-6])>/gi, '\n')
    .replace(/<[^>]+>/g, ' ')
    .replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (ganz, name) => {
      if (name[0] === '#') {
        const code = name[1].toLowerCase() === 'x' ? parseInt(name.slice(2), 16) : parseInt(name.slice(1), 10);
        return code > 0 && code < 0x110000 ? String.fromCodePoint(code) : ganz;
      }
      return ENTITAETEN[name] ?? ENTITAETEN[name.toLowerCase()] ?? ganz;
    })
    .replace(/[ \t]+/g, ' ')
    .replace(/\n[ \t]+/g, '\n')
    .replace(/\n{3,}/g, '\n\n')
    .trim();
}

const absender = adresse($json.from);
const antwortAn = adresse(kopf['reply-to'] ?? '');
// Formular-Benachrichtigungen (z. B. WordPress, Wix) senden von "noreply" mit Reply-To = Kunde.
const kontakt = antwortAn.email ? antwortAn : absender;
const betreff = mimeDekodieren($json.subject ?? '').trim().slice(0, 300);
let nachricht = String($json.textPlain ?? '').trim() || htmlZuText($json.textHtml);
let gekuerzt = false;
if (nachricht.length > MAX_LAENGE) {
  nachricht = nachricht.slice(0, MAX_LAENGE);
  gekuerzt = true;
}

const eigeneAdressen = [KONFIG.kunde.inhaber_email, adresse(KONFIG.betreiber.absender).email, KONFIG.betreiber.alarm_email]
  .map((wert) => String(wert).toLowerCase());
const autoSubmitted = String(kopf['auto-submitted'] ?? 'no').toLowerCase();
const precedence = String(kopf.precedence ?? '').toLowerCase();

let grund = '';
if (!kontakt.email) grund = 'keine Absenderadresse';
else if (eigeneAdressen.includes(kontakt.email)) grund = 'eigene Adresse (Schleifenschutz)';
else if (/^(mailer-daemon|postmaster)@/i.test(absender.email)) grund = 'Unzustellbarkeitsmeldung';
else if (/^(no-?reply|do-?not-?reply|bounce)/i.test(kontakt.email)) grund = 'automatische Nachricht';
else if (autoSubmitted !== 'no' || kopf['x-autoreply'] || kopf['x-autorespond']) grund = 'automatische Antwort';
else if (['bulk', 'list', 'junk'].includes(precedence) || kopf['list-unsubscribe'] || kopf['list-id']) grund = 'Newsletter oder Massenmail';
else if (/^(automatische antwort|abwesenheit|out of office|autoreply|automatic reply|réponse automatique|risposta automatica)/i.test(betreff)) grund = 'Abwesenheitsnotiz';
else if (!nachricht && !betreff) grund = 'leere Nachricht';

if (grund) {
  return { json: { ok: true, verarbeiten: false, grund, lead: { quelle: 'email', eingang } } };
}

return {
  json: {
    ok: true,
    verarbeiten: true,
    lead: {
      quelle: 'email',
      name: kontakt.name,
      email: kontakt.email,
      telefon: '',
      betreff,
      nachricht: gekuerzt ? `${nachricht}\n[... gekürzt]` : nachricht,
      einwilligung: true, // Die Person hat selbst geschrieben; Information gemäss Datenschutzerklärung.
      eingang,
    },
  },
};
