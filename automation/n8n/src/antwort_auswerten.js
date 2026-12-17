// n8n Code-Node "Antwort auswerten" (Modus: Run Once for All Items)
// Liest die Claude-Antwort, faengt Fehler ab und baut die Freigabe-Mail.
const antwort = $input.first().json;
const vorher = $('Eingabe pruefen').first().json;
const { lead, konfig } = vorher;

let analyse = null;
let problem = null;

if (antwort.error) {
  problem = `API-Fehler: ${typeof antwort.error === 'string' ? antwort.error : JSON.stringify(antwort.error)}`;
} else if (antwort.stop_reason === 'refusal') {
  problem = 'Claude hat die Anfrage abgelehnt (refusal).';
} else if (antwort.stop_reason === 'max_tokens') {
  problem = 'Antwort abgeschnitten (max_tokens).';
} else {
  const textBlock = (antwort.content || []).find((b) => b.type === 'text');
  if (!textBlock) {
    problem = 'Keine Textantwort erhalten.';
  } else {
    try {
      analyse = JSON.parse(textBlock.text);
    } catch (e) {
      problem = `Antwort war kein gueltiges JSON: ${e.message}`;
    }
  }
}

const status = problem ? 'manuell' : analyse.kategorie === 'spam' ? 'spam' : 'freigabe';
const dringlich = analyse ? Math.min(5, Math.max(1, Number(analyse.dringlichkeit) || 1)) : 3;

const betreff = problem
  ? `[MANUELL] Neue Anfrage von ${lead.name}`
  : `[${'!'.repeat(dringlich)} ${analyse.kategorie}] ${lead.name}: ${analyse.zusammenfassung}`.slice(0, 180);

const zeilen = [
  `Neue Anfrage ueber das Kontaktformular (${new Date(lead.eingang).toLocaleString('de-DE', { timeZone: 'Europe/Berlin' })})`,
  '',
  `Von: ${lead.name} <${lead.email}>  Tel.: ${lead.telefon || '-'}`,
  '',
  'Nachricht:',
  lead.nachricht,
  '',
  '----------------------------------------',
];
if (problem) {
  zeilen.push(`Automatische Auswertung fehlgeschlagen: ${problem}`, 'Bitte selbst beantworten.');
} else {
  zeilen.push(
    `Kategorie: ${analyse.kategorie}   Dringlichkeit: ${dringlich}/5`,
    `Empfehlung: ${analyse.naechster_schritt}`,
    analyse.fehlende_infos.length ? `Fehlende Infos: ${analyse.fehlende_infos.join(', ')}` : 'Fehlende Infos: keine',
    '',
    'ANTWORT-ENTWURF (KI-gestuetzt, bitte pruefen und dann selbst senden):',
    '',
    analyse.antwort_entwurf,
  );
}

return [{
  json: {
    status,
    an: konfig.inhaber_email,
    betreff,
    text: zeilen.join('\n'),
    lead,
    analyse,
    problem,
    tokens: antwort.usage || null,
  },
}];
