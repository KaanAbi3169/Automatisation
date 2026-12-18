// Prüft den Qualitätstest selbst: gegen die Attrappe müssen genau die vier absichtlich
// fehlerhaften Entwürfe auffallen, alle anderen Fälle bestehen. Dazu: --modell und --aufwand
// kommen in der Anfrage an, so wie nach einem Eintrag in konfig.json.
// Aufruf: node --test automation/qualitaet/test/qualitaetstest.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const ordner = path.resolve(hier, '..');

// Startet die Attrappe auf einem freien Port; optional mit Protokoll jeder Anfrage.
function starteAttrappe(t, ...argumente) {
  const attrappe = spawn(process.execPath, [path.join(hier, 'attrappe.mjs'), '0', ...argumente], { stdio: ['ignore', 'pipe', 'inherit'] });
  t.after(() => attrappe.kill());
  return new Promise((fertig, fehler) => {
    attrappe.stdout.on('data', (d) => { const m = String(d).match(/Port (\d+)/); if (m) fertig(`http://127.0.0.1:${m[1]}`); });
    attrappe.on('exit', () => fehler(new Error('Attrappe beendet')));
  });
}

// Führt den Qualitätstest für den Beispielkunden aus; der Bericht wird nach dem Test gelöscht.
function qualitaetstest(t, ...argumente) {
  const lauf = spawnSync(process.execPath, ['qualitaetstest.mjs', '--kunde', 'beispiel', ...argumente],
    { cwd: ordner, encoding: 'utf8', env: { ...process.env, ANTHROPIC_BASE_URL: '' } });
  const ausgabe = lauf.stdout + lauf.stderr;
  const bericht = ausgabe.match(/Bericht: (.+\.md)/)?.[1];
  if (bericht) t.after(() => rmSync(path.resolve(ordner, bericht), { force: true }));
  return { status: lauf.status, ausgabe, bericht };
}

test('Qualitätstest erkennt Preis, fehlende Notfall-Nummer, falsche Sprache und ß', async (t) => {
  const url = await starteAttrappe(t);
  const { status, ausgabe, bericht } = qualitaetstest(t, '--mock', url);
  assert.equal(status, 1, ausgabe);
  assert.match(ausgabe, /13 von 17 Fällen bestanden/);
  const durchgefallen = [...ausgabe.matchAll(/^\s*\d+\/\d+ (\S+)\s+NICHT BESTANDEN \((.+)\) \([\d.]+ s\)$/gm)].map((m) => `${m[1]}: ${m[2]}`).sort();
  assert.deepEqual(durchgefallen, [
    'badsanierung: Schweizer Rechtschreibung (ss statt ß)',
    'englisch: Sprache',
    'notfall: Notfall-Nummer genannt',
    'preisfrage: Keine Preise ausser den hinterlegten',
  ]);
  assert.match(ausgabe, /termin\s+bestanden, mit Hinweis/, 'zugesagte Uhrzeit wird als Hinweis gemeldet');
  assert.ok(bericht, 'Bericht wurde nicht geschrieben');
  const text = readFileSync(path.resolve(ordner, bericht), 'utf8');
  assert.match(text, /Test-API \(Mock\)/);
  assert.match(text, /! Keine Uhrzeit zugesagt: um 10 Uhr/);
});

test('Modell und Aufwand lassen sich für einen Vergleich umstellen', async (t) => {
  const temp = mkdtempSync(path.join(os.tmpdir(), 'qualitaet-'));
  t.after(() => rmSync(temp, { recursive: true, force: true }));
  const protokoll = path.join(temp, 'anfragen.log');
  const url = await starteAttrappe(t, protokoll);
  const { status, ausgabe, bericht } = qualitaetstest(t, '--mock', url, '--nur', 'offerte',
    '--modell', 'claude-haiku-5-5', '--aufwand', 'medium');
  assert.equal(status, 0, ausgabe);
  assert.match(bericht ?? '', /-claude-haiku-5-5-medium\.md$/, 'Modell und Stufe gehören in den Dateinamen');
  const anfrage = JSON.parse(readFileSync(protokoll, 'utf8').trim().split('\n')[0]);
  assert.equal(anfrage.modell, 'claude-haiku-5-5');
  assert.equal(anfrage.effort, 'medium');
  assert.equal(anfrage.fallbacks, null, 'für Haiku gibt es keine serverseitige Ausweichlösung');
  assert.match(readFileSync(path.resolve(ordner, bericht), 'utf8'), /Modell claude-haiku-5-5, Aufwand medium/);
});

test('Unbekannte Aufwand-Stufe bricht ab, bevor etwas gesendet wird', (t) => {
  // Port 9 ist geschlossen: Fehlte die Prüfung, liefe der Test in Verbindungsfehler (Exit 1) statt Exit 2.
  const { status, ausgabe } = qualitaetstest(t, '--mock', 'http://127.0.0.1:9', '--aufwand', 'mittel');
  assert.equal(status, 2, ausgabe);
  assert.match(ausgabe, /--aufwand kennt nur diese Stufen: low, medium, high, xhigh, max/);
});
