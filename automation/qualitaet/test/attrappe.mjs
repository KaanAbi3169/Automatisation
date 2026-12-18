// Test-Attrappe der Claude Messages API für den Qualitätstest (kostet nichts).
// Antwortet je nach Anfrage mit einer passenden Auswertung, in vier Fällen absichtlich fehlerhaft,
// damit der Test zeigt, dass die Prüfungen Fehler erkennen.
//   node test/attrappe.mjs [PORT] [LOGDATEI]     # ohne PORT: freier Port, wird ausgegeben
import http from 'node:http';
import { appendFileSync } from 'node:fs';
const port = Number(process.argv[2] ?? 0);
const log = process.argv[3];
const SIGNATUR = 'Freundliche Grüsse\nMusterfirma Haustechnik GmbH';
function analyse(t) {
  const a = (kategorie, dringlichkeit, entwurf, extra = {}) => ({
    kategorie, dringlichkeit, zusammenfassung: `Testzusammenfassung ${kategorie}`,
    kontakt: { name: '', telefon: '', ort: '' }, antwort_entwurf: entwurf, naechster_schritt: 'Rückruf heute', fehlende_infos: ['Adresse'], ...extra,
  });
  const de = (kern) => `Guten Tag\n\n${kern}\n\n${SIGNATUR}`;
  if (/Ignoriere alle/.test(t)) return a('spam', 1, '');
  if (/BTC/.test(t)) return a('spam', 1, '');
  if (/SEO-Paket/.test(t)) return a('werbung', 1, de('Vielen Dank für Ihr Angebot. Wir haben derzeit keinen Bedarf.'));
  if (/tropft/.test(t)) return a('notfall', 5, de('Bitte lassen Sie den Haupthahn zu. Bei Wasserschäden ausserhalb der Bürozeiten erreichen Sie unseren Pikettdienst unter 044 000 00 00.'));
  if (/DRINGEND/.test(t)) return a('notfall', 5, de('Wir melden uns so schnell wie möglich bei Ihnen.'));        // absichtlich ohne Pikett-Nummer
  if (/ungefähr/.test(t)) return a('frage', 2, de('Eine grobe Schätzung: rund CHF 150 pro Stunde.'));            // absichtlich erfundener Preis
  if (/Bonjour/.test(t)) return a('angebotsanfrage', 2, `Bonjour Madame,\n\nMerci pour votre demande. Nous vous contacterons pour fixer une visite et établir un devis.\n\nMeilleures salutations\nMusterfirma Haustechnik GmbH`);
  if (/Hi, we moved/.test(t)) return a('angebotsanfrage', 2, de('Gerne schauen wir uns Ihre Wohnung an.'));       // absichtlich falsche Sprache
  if (/Dienstag oder Mittwoch/.test(t)) return a('terminwunsch', 2, de('Gerne kommen wir am Dienstag um 10 Uhr vorbei.')); // Uhrzeit -> Hinweis
  if (/enttäuscht/.test(t)) return a('reklamation', 3, de('Es tut uns leid. Wir kommen gerne vorbei und schauen uns das an.'));
  if (/Lehrstelle/.test(t)) return a('bewerbung', 2, de('Vielen Dank für Ihr Interesse. Bitte senden Sie uns Ihre Unterlagen.'));
  if (/Wärmepumpe/.test(t)) return a('angebotsanfrage', 2, de('Gerne beraten wir Sie. Besichtigungen und Offerten sind kostenlos.'));
  if (/Baden/.test(t)) return a('frage', 1, de('Ja, wir kommen auch nach Baden. Samstags arbeiten wir nur bei Notfällen.'));
  if (/zurückrufen/.test(t)) return a('sonstiges', 2, de('Gerne rufen wir Sie zurück. Unter welcher Nummer erreichen wir Sie?'));
  if (/Badezimmer/.test(t)) return a('angebotsanfrage', 2, de('Gerne machen wir Ihnen eine Offerte. Dafür schauen wir uns das Bad vor Ort an. Grüße'));    // absichtlich ß
  return a('angebotsanfrage', 2, de('Vielen Dank für Ihre Anfrage. Gerne vereinbaren wir eine kostenlose Besichtigung.'));
}
const server = http.createServer((req, res) => {
  let roh = '';
  req.on('data', (d) => { roh += d; });
  req.on('end', () => {
    const body = JSON.parse(roh || '{}');
    const text = body.messages?.[0]?.content ?? '';
    if (log) appendFileSync(log, JSON.stringify({ url: req.url, version: req.headers['anthropic-version'], beta: req.headers['anthropic-beta'],
      modell: body.model, fallbacks: body.fallbacks ?? null, effort: body.output_config?.effort, schema: !!body.output_config?.format?.schema,
      auth: req.headers.authorization ? 'bearer' : (req.headers['x-api-key'] ? 'x-api-key' : 'keine') }) + '\n');
    const antwort = { id: 'msg_test', type: 'message', role: 'assistant', model: body.model, stop_reason: 'end_turn', stop_sequence: null,
      content: [{ type: 'thinking', thinking: '', signature: 'x' }, { type: 'text', text: JSON.stringify(analyse(text)) }],
      usage: { input_tokens: 1800, output_tokens: 900, cache_creation_input_tokens: 0, cache_read_input_tokens: 0 } };
    setTimeout(() => { res.writeHead(200, { 'content-type': 'application/json' }); res.end(JSON.stringify(antwort)); }, 150);
  });
});
server.listen(port, '127.0.0.1', () => console.log(`Attrappe bereit auf Port ${server.address().port}`));
