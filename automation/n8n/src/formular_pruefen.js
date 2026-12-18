// Code-Node "Formular prüfen" (Modus: Run Once for Each Item)
// Prüft die Daten aus dem Website-Formular.
//   ok          -> Formular gültig (sonst Antwort 400 mit fehler[])
//   verarbeiten -> an Claude weitergeben (false bei Bot-Verdacht)
const MAX_LAENGE = 5000;

const daten = $json.body ?? $json;
const kurz = (wert, max) => (typeof wert === 'string' ? wert.trim().slice(0, max) : '');
const eingang = new Date().toISOString();

// Honeypot: Das Feld "hp_url" ist für Menschen unsichtbar. Ist es ausgefüllt, war es ein Bot.
// Antwort trotzdem "ok", damit der Bot nichts merkt; es entstehen keine KI-Kosten.
if (kurz(daten.hp_url, 500)) {
  return { json: { ok: true, verarbeiten: false, grund: 'honeypot', lead: { quelle: 'formular', eingang } } };
}

const lead = {
  quelle: 'formular',
  name: kurz(daten.name, 200),
  email: kurz(daten.email, 254),
  telefon: kurz(daten.telefon, 50),
  betreff: '',
  nachricht: typeof daten.nachricht === 'string' ? daten.nachricht.trim() : '',
  einwilligung: [true, 'true', 'on', '1', 1, 'ja'].includes(daten.einwilligung),
  eingang,
};

const fehler = [];
if (!lead.name) fehler.push('Name fehlt');
if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(lead.email)) fehler.push('E-Mail-Adresse ungültig');
if (!lead.nachricht) fehler.push('Nachricht fehlt');
if (lead.nachricht.length > MAX_LAENGE) fehler.push(`Nachricht zu lang (höchstens ${MAX_LAENGE} Zeichen)`);
if (!lead.einwilligung) fehler.push('Einwilligung zur Datenbearbeitung fehlt');

if (fehler.length > 0) {
  return { json: { ok: false, verarbeiten: false, fehler } };
}
return { json: { ok: true, verarbeiten: true, lead } };
