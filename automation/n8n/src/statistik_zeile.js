// Code-Node "Statistik-Zeile" (Modus: Run Once for Each Item)
// Eine Zeile pro ausgewerteter Anfrage für die n8n-Datentabelle, ohne Personendaten.
// Jede Anfrage wird eine eigene Zeile: gleichzeitige Anfragen gehen so nicht verloren.
const auswertung = $('Antwort auswerten').item.json;
const s = auswertung.statistik;
const z = zeitTeile(new Date(s.eingang));

return {
  json: {
    monat: monatSchluessel(z.jahr, z.monat),
    eingang: s.eingang,
    quelle: s.quelle,
    kategorie: s.kategorie,
    status: auswertung.status,
    dringlichkeit: s.dringlichkeit,
    ausserhalb: s.ausserhalb,
    tokens_ein: s.tokens_ein,
    tokens_aus: s.tokens_aus,
  },
};
