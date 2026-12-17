// Führt den Code eines n8n Code-Nodes aus einem gebauten Workflow ausserhalb von n8n aus,
// mit denselben Variablen, die n8n bereitstellt ($json, $input, $('Node').item, statische Daten).
// Genutzt von den Tests (automation/n8n/tests/) und vom Qualitätstest (automation/qualitaet/).

// Code eines Nodes holen; optional die Konfiguration (KONFIG) vorher abändern.
export function codeVon(workflow, name, aendern) {
  const knoten = workflow.nodes.find((n) => n.name === name);
  if (!knoten) throw new Error(`Node "${name}" fehlt im Workflow ${workflow.name}`);
  let code = knoten.parameters.jsCode;
  if (aendern) {
    const start = code.indexOf('const KONFIG = ');
    const ende = code.indexOf('};\n\n', start) + 2;
    const konfig = JSON.parse(code.slice(start + 'const KONFIG = '.length, ende - 1));
    aendern(konfig);
    code = `${code.slice(0, start)}const KONFIG = ${JSON.stringify(konfig, null, 2)};${code.slice(ende)}`;
  }
  return code;
}

// Die Konfiguration aus dem Code eines Nodes lesen.
export function konfigVon(workflow, name) {
  let konfig;
  codeVon(workflow, name, (k) => { konfig = k; });
  return konfig;
}

// Führt Code aus wie ein n8n Code-Node. jetzt: feste Uhrzeit für Tests.
export function fuehreAus(code, { json = {}, items, knoten = {}, statisch = {}, jetzt } = {}) {
  const Zeit = jetzt
    ? class extends Date {
      constructor(...werte) { if (werte.length === 0) super(jetzt); else super(...werte); }
      static now() { return new Date(jetzt).getTime(); }
    }
    : Date;
  const $ = (name) => ({ item: { json: knoten[name] }, first: () => ({ json: knoten[name] }) });
  const $input = { item: { json }, first: () => ({ json }), all: () => items ?? [{ json }] };
  // eslint-disable-next-line no-new-func
  const fn = new Function('$json', '$input', '$', '$getWorkflowStaticData', 'Date', code);
  return fn(json, $input, $, () => statisch, Zeit);
}
