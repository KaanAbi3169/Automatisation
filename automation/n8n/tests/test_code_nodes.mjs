// Testet die Logik der n8n-Code-Nodes ohne n8n und ohne API-Kosten.
// Aufruf:  node --test automation/n8n/tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const src = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'src');
const lade = (datei) => readFileSync(path.join(src, datei), 'utf8');

// Simuliert die n8n-Umgebung: $input und $('Node-Name').
function fuehreAus(datei, eingabe, andereNodes = {}) {
  const $input = { first: () => ({ json: eingabe }), all: () => [{ json: eingabe }] };
  const $ = (name) => ({ first: () => ({ json: andereNodes[name] }) });
  return new Function('$input', '$', lade(datei))($input, $);
}

const guteAnfrage = {
  body: {
    name: 'Erika Muster',
    email: 'erika@example.de',
    nachricht: 'Unsere Heizung ist seit heute Morgen aus. Koennen Sie vorbeikommen?',
    einwilligung: 'on',
  },
};

test('gueltige Anfrage erzeugt Claude-Request mit Schema', () => {
  const [{ json }] = fuehreAus('eingabe_pruefen.js', guteAnfrage);
  assert.equal(json.ok, true);
  assert.equal(json.claudeBody.model, 'claude-opus-5-5');
  assert.equal(json.claudeBody.output_config.format.type, 'json_schema');
  assert.ok(json.claudeBody.messages[0].content.includes('<anfrage>'));
  assert.equal(json.claudeBody.thinking, undefined, 'Opus 5.5: thinking nicht setzen');
});

test('fehlende Einwilligung und falsche E-Mail werden abgelehnt', () => {
  const [{ json }] = fuehreAus('eingabe_pruefen.js', { body: { name: 'X', email: 'kaputt', nachricht: 'Hi' } });
  assert.equal(json.ok, false);
  assert.ok(json.fehler.some((f) => f.includes('email')));
  assert.ok(json.fehler.some((f) => f.includes('einwilligung')));
});

const vorher = fuehreAus('eingabe_pruefen.js', guteAnfrage)[0].json;
const nodes = { 'Eingabe pruefen': vorher };

test('erfolgreiche Claude-Antwort wird zur Freigabe-Mail', () => {
  const analyse = {
    kategorie: 'notfall', dringlichkeit: 5, zusammenfassung: 'Heizungsausfall',
    antwort_entwurf: 'Sehr geehrte Frau Muster, ...', naechster_schritt: 'Heute zurueckrufen',
    fehlende_infos: ['Adresse'],
  };
  const antwort = { stop_reason: 'end_turn', content: [{ type: 'thinking', thinking: '' }, { type: 'text', text: JSON.stringify(analyse) }], usage: { input_tokens: 500, output_tokens: 300 } };
  const [{ json }] = fuehreAus('antwort_auswerten.js', antwort, nodes);
  assert.equal(json.status, 'freigabe');
  assert.ok(json.betreff.startsWith('[!!!!! notfall]'));
  assert.ok(json.text.includes('ANTWORT-ENTWURF'));
  assert.equal(json.an, 'inhaber@example.com');
});

test('refusal, API-Fehler und kaputtes JSON landen bei "manuell"', () => {
  for (const antwort of [
    { stop_reason: 'refusal', content: [] },
    { error: { message: 'overloaded' } },
    { stop_reason: 'end_turn', content: [{ type: 'text', text: 'kein json' }] },
  ]) {
    const [{ json }] = fuehreAus('antwort_auswerten.js', antwort, nodes);
    assert.equal(json.status, 'manuell');
    assert.ok(json.betreff.startsWith('[MANUELL]'));
  }
});

test('Spam wird markiert', () => {
  const analyse = { kategorie: 'spam', dringlichkeit: 1, zusammenfassung: 'Werbung', antwort_entwurf: '-', naechster_schritt: 'ignorieren', fehlende_infos: [] };
  const [{ json }] = fuehreAus('antwort_auswerten.js', { stop_reason: 'end_turn', content: [{ type: 'text', text: JSON.stringify(analyse) }] }, nodes);
  assert.equal(json.status, 'spam');
});
