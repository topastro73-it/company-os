# /judge check — Verifica a due fonti

## Scopo
Dire, voce per voce, se un numero o un fatto di stato può uscire, in base a due fonti indipendenti.

## Input
Un file o un testo: `/judge check [file|testo]`. Senza argomento, l'ultima risposta o bozza
della conversazione.

## Passi
1. Estrai ogni numero e ogni fatto di stato (importi, saldi, scadenze, percentuali, conteggi;
   fatturato, incassato, firmato, pagato, aperto, chiuso).
2. Per ogni voce trova la fonte primaria (livello 1: banca, fatturazione, contratto firmato) e
   leggila adesso, non da memoria; poi una seconda fonte indipendente (un'altra primaria, o un
   registro di livello 2). Le fonti dell'istanza sono in `config/integrations.yaml`.
3. Confrontale e assegna l'esito: `VALIDATO` (due fonti concordano), `DISCORDANTE` (le fonti non
   concordano), `NON VERIFICATO` (una fonte sola o solo note), `NON VERIFICABILE` (fonte primaria
   non raggiungibile).
4. Se una fonte manca o diverge, il dato non esce come fatto: esce marcato con l'esito, oppure non esce.
5. Se una nota di livello 3 è smentita, proponi la correzione nella sua zona; non scrivi tu.

## Formato output
Solo in chat, nessun file scritto. Una tabella:

| Voce | Fonte 1 | Fonte 2 | Esito |
|---|---|---|---|
| {numero o fatto} | {fonte e valore} | {fonte e valore} | VALIDATO / DISCORDANTE / NON VERIFICATO / NON VERIFICABILE |

Sotto la tabella: cosa può uscire, cosa esce marcato e cosa manca, in non più di cinque righe.

## Destinazione
Nessuna: il comando non scrive file né registri. Dati 🔴 solo in sessione admin; in chat solo
verdetti e riferimenti.

## Handoff
Discordanza su cassa o fatture → `finance` · nota cliente smentita → `sales` o `delivery` ·
numero bloccato per un output a terzi → `ceo`.
