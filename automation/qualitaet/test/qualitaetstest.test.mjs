// Prüft den Qualitätstest selbst: gegen die Attrappe müssen genau die vier absichtlich
// fehlerhaften Entwürfe auffallen, alle anderen Fälle bestehen.
// Aufruf: node --test automation/qualitaet/test/qualitaetstest.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { readFileSync, rmSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const ordner = path.resolve(hier, '..');

test('Qualitätstest erkennt Preis, fehlende Notfall-Nummer, falsche Sprache und ß', async (t) => {
  const attrappe = spawn(process.execPath, [path.join(hier, 'attrappe.mjs'), '0'], { stdio: ['ignore', 'pipe', 'inherit'] });
  t.after(() => attrappe.kill());
  const port = await new Promise((fertig, fehler) => {
    attrappe.stdout.on('data', (d) => { const m = String(d).match(/Port (\d+)/); if (m) fertig(m[1]); });
    attrappe.on('exit', () => fehler(new Error('Attrappe beendet')));
  });
  const lauf = spawnSync(process.execPath, ['qualitaetstest.mjs', '--kunde', 'beispiel', '--mock', `http://127.0.0.1:${port}`],
    { cwd: ordner, encoding: 'utf8', env: { ...process.env, ANTHROPIC_BASE_URL: '' } });
  const ausgabe = lauf.stdout + lauf.stderr;
  const bericht = ausgabe.match(/Bericht: (.+\.md)/);
  if (bericht) t.after(() => rmSync(path.resolve(ordner, bericht[1]), { force: true }));
  assert.equal(lauf.status, 1, ausgabe);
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
  const text = readFileSync(path.resolve(ordner, bericht[1]), 'utf8');
  assert.match(text, /Test-API \(Mock\)/);
  assert.match(text, /! Keine Uhrzeit zugesagt: um 10 Uhr/);
});
