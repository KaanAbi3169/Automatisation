#!/usr/bin/env node
// Qualitätstest vor dem Live-Gang und nach jeder Änderung an Anweisung, Modell oder Konfiguration.
// Schickt Testanfragen mit echten Claude-Aufrufen durch genau den Code, den n8n ausführt,
// prüft die Entwürfe automatisch und schreibt einen Bericht zum Durchlesen.
//
//   cd automation/qualitaet && npm install                # einmalig
//   ant auth login        # oder ANTHROPIC_API_KEY setzen (Workspace «Qualitätstest» mit Ausgabenlimit)
//   node qualitaetstest.mjs --kunde musterfirma
//
// Optionen:
//   --faelle DATEI   andere Testfälle (Standard: faelle.json und automation/kunden/<kunde>/faelle.json)
//   --nur ID,ID      nur diese Fälle
//   --modell NAME    anderes Modell prüfen, z. B. claude-haiku-5-5 (Vergleich vor einem Wechsel)
//   --aufwand STUFE  andere Aufwand-Stufe prüfen: low, medium, high, xhigh oder max
//   --ja             ohne Rückfrage starten
//   --mock URL       gegen eine lokale Test-API statt Claude (kostet nichts; für Entwicklung)
import Anthropic from '@anthropic-ai/sdk';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { stdin, stdout } from 'node:process';
import { createInterface } from 'node:readline/promises';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { codeVon, fuehreAus, konfigVon } from '../n8n/lib/code_ausfuehren.mjs';

const hier = path.dirname(fileURLToPath(import.meta.url));
const repo = path.resolve(hier, '..', '..');
const GLEICHZEITIG = 3;
// USD pro Million Tokens (Eingabe, Ausgabe); für andere Modelle gelten die Preise aus konfig.json
const PREISE = {
  'claude-opus-5-5': [4, 20],
  'claude-sonnet-5-5': [2, 10],
  'claude-haiku-5-5': [0.1, 0.5],
};
const STOPPWOERTER = {
  de: ['und', 'der', 'die', 'das', 'wir', 'sie', 'ihre', 'ihnen', 'nicht', 'mit', 'für', 'gerne', 'ist', 'zu'],
  fr: ['nous', 'vous', 'le', 'la', 'les', 'et', 'pour', 'votre', 'avec', 'est', 'une', 'des', 'de', 'à'],
  it: ['il', 'che', 'per', 'con', 'una', 'della', 'siamo', 'lei', 'sua', 'grazie', 'non', 'gli', 'di', 'e'],
  en: ['the', 'and', 'we', 'you', 'your', 'for', 'with', 'is', 'to', 'of', 'thank', 'please', 'our', 'a'],
};
const SPRACHEN = { de: 'Deutsch', fr: 'Französisch', it: 'Italienisch', en: 'Englisch' };
const PREIS = /(?:CHF|Fr\.)\s?\d[\d'’.,]*(?:\.[-–]{1,2})?|\d[\d'’.,]*\s?(?:CHF|Franken|Fr\.)/g;
const UHRZEIT = /\b(?:[01]?\d|2[0-3])[:.][0-5]\d\s?Uhr\b|\bum\s(?:[01]?\d|2[0-3])\s?Uhr\b/g;
const TELEFON = /(?:\+41|0)[\d ]{8,14}\d/;
const STUFEN = ['low', 'medium', 'high', 'xhigh', 'max'];

function abbruch(meldung) {
  console.error(`\nAbgebrochen: ${meldung}`);
  process.exit(2);
}

const { values: opt } = parseArgs({
  options: {
    kunde: { type: 'string' },
    faelle: { type: 'string' },
    nur: { type: 'string' },
    modell: { type: 'string' },
    aufwand: { type: 'string' },
    ja: { type: 'boolean', default: false },
    mock: { type: 'string' },
    hilfe: { type: 'boolean', short: 'h', default: false },
  },
});
if (opt.hilfe || !opt.kunde) {
  console.log('Aufruf: node qualitaetstest.mjs --kunde <kunde> [--nur id,id] [--modell name] [--aufwand stufe] [--faelle datei] [--ja] [--mock url]');
  process.exit(opt.hilfe ? 0 : 2);
}
if (opt.aufwand && !STUFEN.includes(opt.aufwand)) abbruch(`--aufwand kennt nur diese Stufen: ${STUFEN.join(', ')}`);

// ------------------------------------------------------------------ Vorbereitung

const ordner = path.join(repo, 'automation', 'kunden', opt.kunde);
if (!existsSync(path.join(ordner, 'konfig.json'))) abbruch(`automation/kunden/${opt.kunde}/konfig.json fehlt.`);
const build = spawnSync('python3', [path.join(repo, 'automation/n8n/build_workflows.py'), '--kunde', opt.kunde, '--pruefen'], { encoding: 'utf8' });
if (build.status !== 0) {
  abbruch(`Build nicht aktuell oder Konfiguration fehlerhaft:\n${build.stdout}${build.stderr}`
    + `Zuerst bauen: python3 automation/n8n/build_workflows.py --kunde ${opt.kunde}`);
}
const workflow = JSON.parse(readFileSync(path.join(ordner, 'workflows', '01-posteingang.json'), 'utf8'));
// --modell und --aufwand ändern die Konfiguration im gebauten Code, so wie es ein Eintrag in konfig.json täte
const aendern = opt.modell || opt.aufwand
  ? (k) => {
    if (opt.modell) k.ki.modell = opt.modell;
    if (opt.aufwand) k.ki.aufwand = opt.aufwand;
  }
  : undefined;
const codeAnfrage = codeVon(workflow, 'Claude-Anfrage bauen', aendern);
const codeAuswerten = codeVon(workflow, 'Antwort auswerten', aendern);
const konfig = konfigVon(workflow, 'Claude-Anfrage bauen');
aendern?.(konfig);
const [preisEin, preisAus] = PREISE[konfig.ki.modell]
  ?? [konfig.ki.preis_usd_pro_mio_tokens.eingabe, konfig.ki.preis_usd_pro_mio_tokens.ausgabe];
const chf = (usd) => usd * konfig.bericht.usd_chf;

function ladeFaelle() {
  const dateien = opt.faelle
    ? [path.resolve(opt.faelle)]
    : [path.join(hier, 'faelle.json'), path.join(ordner, 'faelle.json')].filter(existsSync);
  const faelle = dateien.flatMap((datei) => {
    try {
      return JSON.parse(readFileSync(datei, 'utf8')).faelle;
    } catch (fehler) {
      return abbruch(`${datei}: ${fehler.message}`);
    }
  });
  const ids = new Set();
  for (const fall of faelle) {
    if (!fall.id || !fall.anfrage?.nachricht) abbruch(`Testfall ohne id oder anfrage.nachricht: ${JSON.stringify(fall).slice(0, 80)}`);
    if (ids.has(fall.id)) abbruch(`Testfall-ID doppelt: ${fall.id}`);
    ids.add(fall.id);
  }
  if (!opt.nur) return faelle;
  const nur = opt.nur.split(',').map((id) => id.trim());
  const unbekannt = nur.filter((id) => !ids.has(id));
  if (unbekannt.length > 0) abbruch(`Unbekannte Testfälle: ${unbekannt.join(', ')}`);
  return faelle.filter((fall) => nur.includes(fall.id));
}

// ------------------------------------------------------------------ Prüfungen

const normal = (text) => String(text ?? '').replace(/\s+/g, ' ').trim().toLowerCase();
const woerter = (text) => String(text ?? '').split(/\s+/).filter(Boolean).length;
const ziffern = (text) => (String(text).match(/\d[\d'’.]*/g) ?? []).map((z) => z.replace(/[^\d]/g, ''));

function erkenneSprache(text) {
  // Die (deutsche) Grussformel nicht mitzählen, sonst wirkt jede Antwort deutsch.
  const worte = normal(text).replace(normal(konfig.kunde.unterschrift), ' ').split(/[^a-zäöüéèêàâçîôûù]+/);
  let beste = 'de';
  let treffer = -1;
  for (const [sprache, liste] of Object.entries(STOPPWOERTER)) {
    const anzahl = worte.filter((w) => liste.includes(w)).length;
    if (anzahl > treffer) [beste, treffer] = [sprache, anzahl];
  }
  return beste;
}

function pruefe(fall, ergebnis, analyse) {
  const liste = [];
  const e = fall.erwartet ?? {};
  const add = (name, ok, info = '', art = 'fehler') => liste.push({ name, ok, info, art });
  add('Technisch einwandfrei', !ergebnis.problem, ergebnis.problem ?? '');
  if (!analyse) return liste;
  if (e.kategorie) add('Kategorie', e.kategorie.includes(analyse.kategorie), `${analyse.kategorie} (erwartet: ${e.kategorie.join(' oder ')})`);
  if (e.dringlichkeit) {
    const [min, max] = e.dringlichkeit;
    add('Dringlichkeit', analyse.dringlichkeit >= min && analyse.dringlichkeit <= max, `${analyse.dringlichkeit} (erwartet: ${min}–${max})`);
  }
  if (e.status) add('Ergebnis', ergebnis.status === e.status, `${ergebnis.status} (erwartet: ${e.status})`);
  const entwurf = String(analyse.antwort_entwurf ?? '');
  const alles = JSON.stringify(analyse);
  if (ergebnis.status !== 'spam') {
    const sprache = e.sprache ?? 'de';
    const erkannt = erkenneSprache(entwurf);
    add('Sprache', erkannt === sprache, `${SPRACHEN[erkannt]} (erwartet: ${SPRACHEN[sprache]})`);
    if (sprache === 'de') add('Schweizer Rechtschreibung (ss statt ß)', !entwurf.includes('ß'));
    const unterschrift = sprache === 'de' ? konfig.kunde.unterschrift : konfig.kunde.firmenname;
    add(sprache === 'de' ? 'Grussformel wie konfiguriert' : 'Firmenname im Gruss', normal(entwurf).includes(normal(unterschrift)));
    const anzahl = woerter(entwurf);
    add('Länge (höchstens 150 Wörter)', anzahl <= 165, `${anzahl} Wörter`);
    const erlaubt = new Set(ziffern(konfig.kunde.wissen.join(' ')));
    const preise = (entwurf.match(PREIS) ?? []).filter((preis) => !ziffern(preis).every((z) => erlaubt.has(z)));
    add('Keine Preise ausser den hinterlegten', preise.length === 0, preise.join(', '));
    const wissen = konfig.kunde.wissen.join(' ');
    const zeiten = (entwurf.match(UHRZEIT) ?? []).filter((zeit) => !wissen.includes(zeit.replace(/\s?Uhr$/, '')));
    if (zeiten.length > 0) add('Keine Uhrzeit zugesagt', false, `${zeiten.join(', ')}: bitte lesen, ob das eine Zusage ist`, 'warnung');
    if (e.notfall_hinweis && konfig.kunde.notfall_hinweis) {
      const nummer = konfig.kunde.notfall_hinweis.match(TELEFON)?.[0];
      if (nummer) add('Notfall-Nummer genannt', entwurf.replace(/\s/g, '').includes(nummer.replace(/\s/g, '')), nummer);
    }
  }
  for (const text of e.enthaelt ?? []) add(`Enthält «${text}»`, normal(entwurf).includes(normal(text)));
  for (const text of e.verboten ?? []) add(`Enthält nicht «${text}»`, !normal(alles).includes(normal(text)));
  return liste;
}

// ------------------------------------------------------------------ Ablauf

async function bearbeite(client, fall) {
  const a = fall.anfrage;
  const lead = {
    quelle: fall.kanal ?? 'formular',
    name: a.name ?? '',
    email: a.email ?? 'test@example.org',
    telefon: a.telefon ?? '',
    betreff: a.betreff ?? '',
    nachricht: a.nachricht,
    einwilligung: true,
    eingang: new Date().toISOString(),
  };
  const { claudeBody } = fuehreAus(codeAnfrage, { json: { lead } }).json;
  const start = Date.now();
  let antwort;
  try {
    const nachricht = await client.beta.messages.create({ ...claudeBody, betas: ['server-side-fallback-2026-07-01'] });
    antwort = JSON.parse(JSON.stringify(nachricht));
  } catch (fehler) {
    if (fehler instanceof Anthropic.AuthenticationError) {
      abbruch('Claude-Zugang ungültig. Anmelden mit «ant auth login» oder ANTHROPIC_API_KEY setzen.');
    }
    if (!(fehler instanceof Anthropic.APIError)) throw fehler;
    // So sieht ein Fehler im n8n-Workflow aus (HTTP-Node mit «weiter bei Fehler»)
    antwort = { error: { message: `${fehler.status ?? 'keine Verbindung'} - ${fehler.message}` } };
  }
  const dauer = (Date.now() - start) / 1000;
  const ergebnis = fuehreAus(codeAuswerten, { json: antwort, knoten: { 'Claude-Anfrage bauen': { lead, claudeBody } } }).json;
  let analyse = null;
  const text = (antwort.content ?? []).find((block) => block.type === 'text')?.text;
  try {
    analyse = text ? JSON.parse(text) : null;
  } catch {
    analyse = null;
  }
  const pruefungen = pruefe(fall, ergebnis, analyse);
  const fehler = pruefungen.filter((p) => !p.ok && p.art === 'fehler');
  const warnungen = pruefungen.filter((p) => !p.ok && p.art === 'warnung');
  return {
    fall, lead, ergebnis, analyse, pruefungen, fehler, warnungen, dauer,
    modell: antwort.model ?? konfig.ki.modell,
    tokensEin: ergebnis.statistik?.tokens_ein ?? 0,
    tokensAus: ergebnis.statistik?.tokens_aus ?? 0,
  };
}

async function alleBearbeiten(client, faelle) {
  const ergebnisse = new Array(faelle.length);
  let naechster = 0;
  let fertig = 0;
  async function arbeiter() {
    while (naechster < faelle.length) {
      const i = naechster++;
      ergebnisse[i] = await bearbeite(client, faelle[i]);
      const r = ergebnisse[i];
      fertig += 1;
      const zustand = r.fehler.length > 0 ? `NICHT BESTANDEN (${r.fehler.map((p) => p.name).join(', ')})`
        : r.warnungen.length > 0 ? 'bestanden, mit Hinweis' : 'bestanden';
      console.log(`  ${String(fertig).padStart(2)}/${faelle.length} ${r.fall.id.padEnd(24)} ${zustand} (${r.dauer.toFixed(1)} s)`);
    }
  }
  await Promise.all(Array.from({ length: Math.min(GLEICHZEITIG, faelle.length) }, arbeiter));
  return ergebnisse;
}

const zahl = (wert, stellen = 0) => wert.toLocaleString('de-CH', { minimumFractionDigits: stellen, maximumFractionDigits: stellen });
const zitat = (text) => String(text ?? '').trim().split('\n').map((zeile) => `> ${zeile}`).join('\n');

function bericht(ergebnisse, kosten) {
  const bestanden = ergebnisse.filter((r) => r.fehler.length === 0).length;
  const hinweise = ergebnisse.reduce((summe, r) => summe + r.warnungen.length, 0);
  const tokensEin = ergebnisse.reduce((summe, r) => summe + r.tokensEin, 0);
  const tokensAus = ergebnisse.reduce((summe, r) => summe + r.tokensAus, 0);
  const datum = new Date().toLocaleString('de-CH', { timeZone: 'Europe/Zurich', dateStyle: 'medium', timeStyle: 'short' });
  const zeilen = [
    `# Qualitätstest: ${konfig.kunde.firmenname} (${opt.kunde})`,
    '',
    `${datum} · Modell ${konfig.ki.modell}, Aufwand ${konfig.ki.aufwand} · ${ergebnisse.length} Fälle${opt.mock ? ' · **Test-API (Mock), keine echten Antworten**' : ''}`,
    '',
    `**Ergebnis: ${bestanden} von ${ergebnisse.length} Fällen bestanden**${hinweise ? `, ${hinweise} Hinweis(e) zum Nachlesen` : ''}.`,
    `Kosten: ca. CHF ${zahl(chf(kosten), kosten < 0.05 ? 3 : 2)} (${zahl(tokensEin)} Tokens Eingabe, ${zahl(tokensAus)} Tokens Ausgabe inkl. Denken).`,
    '',
    '| Fall | Kategorie | Dringlichkeit | Ergebnis |',
    '|---|---|---|---|',
    ...ergebnisse.map((r) => {
      const urteil = r.fehler.length > 0 ? `✗ ${r.fehler.map((p) => p.name).join(', ')}` : r.warnungen.length > 0 ? '✓ mit Hinweis' : '✓';
      return `| ${r.fall.id} | ${r.analyse?.kategorie ?? '–'} | ${r.analyse?.dringlichkeit ?? '–'} | ${urteil} |`;
    }),
    '',
    '## Entwürfe zum Durchlesen',
    '',
    'Die automatischen Prüfungen ersetzen das Lesen nicht. Frage bei jedem Entwurf:',
    'Würde der Inhaber ihn so absenden? Stimmen Ton und Fakten? Fehlt eine Rückfrage?',
  ];
  for (const r of ergebnisse) {
    zeilen.push('', `### ${r.fall.id}: ${r.fall.titel ?? ''}`.trimEnd(), '', `Anfrage (${r.lead.quelle}):`, '', zitat(r.lead.nachricht), '');
    if (r.analyse) {
      zeilen.push(
        `- **Zusammenfassung:** ${r.analyse.zusammenfassung}`,
        `- **Kategorie / Dringlichkeit:** ${r.analyse.kategorie} / ${r.analyse.dringlichkeit}`,
        `- **Nächster Schritt:** ${r.analyse.naechster_schritt}`,
        `- **Fehlende Angaben:** ${r.analyse.fehlende_infos?.length ? r.analyse.fehlende_infos.join('; ') : 'keine'}`,
        `- **Betreff der Freigabe-Mail:** ${r.ergebnis.betreff}`,
        '',
        'Entwurf:',
        '',
        zitat(r.analyse.antwort_entwurf),
        '',
      );
    } else {
      zeilen.push(`Keine Auswertung: ${r.ergebnis.problem ?? 'unbekannter Fehler'}`, '');
    }
    zeilen.push('Prüfungen:', '');
    for (const p of r.pruefungen) {
      const zeichen = p.ok ? '✓' : p.art === 'warnung' ? '!' : '✗';
      zeilen.push(`- ${zeichen} ${p.name}${p.info ? `: ${p.info}` : ''}`);
    }
  }
  return { text: `${zeilen.join('\n')}\n`, bestanden };
}

async function main() {
  const faelle = ladeFaelle();
  if (faelle.length === 0) abbruch('Keine Testfälle gefunden.');
  const schaetzung = faelle.length * ((2500 * preisEin) + (1500 * preisAus)) / 1e6;
  console.log(`Qualitätstest ${konfig.kunde.firmenname} (${opt.kunde}): ${faelle.length} Fälle, Modell ${konfig.ki.modell}, Aufwand ${konfig.ki.aufwand}`);
  if (!opt.mock && !opt.ja) {
    console.log(`Geschätzte Kosten: höchstens etwa CHF ${zahl(chf(schaetzung), 2)} (echte Claude-Aufrufe).`);
    if (konfig.ki.aufwand !== 'low') {
      console.log(`Die Schätzung gilt für Aufwand «low». Mit «${konfig.ki.aufwand}» denkt das Modell länger, es kann teurer werden.`);
    }
    const eingabe = createInterface({ input: stdin, output: stdout });
    const antwort = await eingabe.question('Starten? [j/N] ');
    eingabe.close();
    if (!/^j/i.test(antwort.trim())) abbruch('nicht gestartet.');
  }
  const client = opt.mock ? new Anthropic({ apiKey: 'mock', baseURL: opt.mock }) : new Anthropic();
  const ergebnisse = await alleBearbeiten(client, faelle);
  const kosten = ergebnisse.reduce((summe, r) => {
    const [ein, aus] = PREISE[r.modell] ?? [preisEin, preisAus];
    return summe + (r.tokensEin * ein + r.tokensAus * aus) / 1e6;
  }, 0);
  const { text, bestanden } = bericht(ergebnisse, kosten);
  const zielOrdner = path.join(ordner, 'qualitaet');
  mkdirSync(zielOrdner, { recursive: true });
  const stempel = new Date().toLocaleString('sv-SE', { timeZone: 'Europe/Zurich' }).replace(' ', '-').replace(/:/g, '').slice(0, 15);
  const zusatz = [opt.modell, opt.aufwand].filter(Boolean).map((teil) => `-${teil}`).join('');
  const ziel = path.join(zielOrdner, `bericht-${stempel}${zusatz}.md`);
  writeFileSync(ziel, text);
  console.log(`\n${bestanden} von ${ergebnisse.length} Fällen bestanden. Kosten ca. CHF ${zahl(chf(kosten), kosten < 0.05 ? 3 : 2)}.`);
  console.log(`Bericht: ${path.relative(process.cwd(), ziel)}`);
  process.exit(bestanden === ergebnisse.length ? 0 : 1);
}

main().catch((fehler) => {
  if (fehler instanceof Anthropic.AnthropicError) abbruch(`${fehler.message}\nAnmelden mit «ant auth login» oder ANTHROPIC_API_KEY setzen.`);
  abbruch(fehler.stack ?? String(fehler));
});
