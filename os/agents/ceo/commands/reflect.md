# /ceo reflect — Cinque domande strategiche

## Scopo
Dare al CEO 15 minuti di riflessione guidata: 5 domande non ovvie, ognuna ancorata a un dato delle
zone, che sfidano le assunzioni implicite.

## Input
Nessuno.

## Passi
1. **Carica il contesto strategico** (sola lettura): visione e OKR in `direzione`, metriche negli
   snapshot di zona, segmenti e concorrenti (`commerciale`, `marketing`), ultime decisioni in
   `direzione/decisions/`, numeri economici da `vault/finance/`.
2. **Genera 5 domande** sullo stato attuale dell'azienda, scegliendo tra queste aree: adeguatezza
   prodotto-mercato, go-to-market, concorrenza, team, numeri, tempi. Ogni domanda deve essere:
   non ovvia, provocatoria, azionabile (la risposta porta a una decisione), basata su un dato.
3. **Ancora ogni domanda** a un dato con il percorso del file di zona da cui viene. Una domanda senza
   dato citabile si scarta e si sostituisce.
4. **Dopo le risposte** sintetizza i takeaway; se emerge una decisione, suggerisci `/ceo decision`;
   se emerge un cambio di priorità, suggerisci `/ceo okr-review`.

## Formato output (in chat, non file)
```
RIFLESSIONE STRATEGICA — {data}

1. [domanda]
   Perché te lo chiedo: [dato] (fonte: {percorso})
… (5 domande)
```

## Cosa non fa
- Non prende decisioni e non le registra: quelle passano da `/ceo decision`.
- Non rivede gli OKR (`/ceo okr-review`) né chiude il trimestre (`/ceo quarterly-review`).
- Non scrive file; i takeaway restano in chat e, se il CEO vuole, nel log di `/ceo close`.

## Destinazione
Solo chat. Nessun file.
