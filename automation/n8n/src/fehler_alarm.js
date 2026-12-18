// Code-Node "Alarm aufbereiten" (Modus: Run Once for All Items)
// Läuft im Fehler-Workflow, wenn ein anderer Workflow dieses Kunden scheitert.
// Die Alarm-Mail geht an den Betreiber (dich), nicht an den Kunden.
const e = $json.execution ?? null;
const t = $json.trigger ?? null;
const w = $json.workflow ?? {};
const fehler = e?.error ?? t?.error ?? {};
const knoten = e?.lastNodeExecuted ?? '';

const tipps = [];
if (/mail|smtp|bericht|hinweis|freigabe/i.test(knoten)) {
  tipps.push('SMTP-Zugang prüfen (Passwort geändert? Postfach voll? Versandlimit erreicht?).');
}
if (/e-mail eingehend|imap/i.test(knoten) || t) {
  tipps.push('IMAP-Zugang des KI-Postfachs prüfen (Passwort, Server, Port).');
}
if (/claude/i.test(knoten)) {
  tipps.push('Claude API prüfen: Schlüssel gültig? Ausgabenlimit in der Console erreicht?');
}
tipps.push('Fehlgeschlagene Ausführung in n8n öffnen (Menü "Executions"), Ursache beheben, Workflow testen.');

const text = [
  `Kunde: ${KONFIG.kunde.firmenname} (${KONFIG.kunde.slug})`,
  `Workflow: ${w.name ?? '-'} (ID ${w.id ?? '-'})`,
  `Zeit: ${datumZeit(new Date())}`,
  t ? 'Fehler beim Start eines Triggers (z. B. Postfach nicht erreichbar)' : `Fehler im Knoten: ${knoten || '-'}`,
  `Meldung: ${String(fehler.message ?? '-').slice(0, 500)}`,
  fehler.description ? `Details: ${String(fehler.description).slice(0, 500)}` : '',
  e?.url ? `Ausführung ansehen: ${e.url}` : '',
  '',
  'Was tun?',
  ...tipps.map((tipp, i) => `${i + 1}. ${tipp}`),
  '',
  'Hinweis: Fehlgeschlagene Ausführungen enthalten unter Umständen Personendaten und werden nach 14 Tagen automatisch gelöscht.',
].filter((zeile, i, alle) => zeile !== '' || alle[i - 1] !== '').join('\n');

return [{
  json: {
    an: KONFIG.betreiber.alarm_email,
    betreff: `[ALARM] ${KONFIG.kunde.firmenname}: ${w.name ?? 'Workflow'} fehlgeschlagen`.slice(0, 180),
    text,
  },
}];
