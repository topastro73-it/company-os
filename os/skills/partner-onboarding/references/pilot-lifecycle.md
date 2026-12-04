# Ciclo dei clienti pilota

Blocco generico per la Fase 1–3 dell'onboarding: come un cliente passa da prospect a cliente
attivo del partner. Vale per qualsiasi prodotto: «utilizzo» è la prima azione utile fatta con la
piattaforma (un report, una proposta, una campagna, un'analisi), non un accesso qualsiasi.

## Stati

| Stato | Chi è | Si entra quando | Si esce quando |
|-------|-------|-----------------|----------------|
| Prospect | Azienda nella lista target del partner, non ancora contattata o senza risposta | È validata e prioritizzata (task 2.6) | Accetta un assessment o una demo gratuita |
| Cliente pilota | Ha accettato di provare la piattaforma con il partner | Il partner lo importa nella piattaforma (task 1.4) | Ha completato il primo utilizzo e ne ha visto il report |
| Cliente attivo | Usa la piattaforma con regolarità e ha un accordo commerciale | Primo accordo o proposta accettata | Smette di usarla per 30 giorni (passa a «a rischio» in `customer-success`) |
| Perso | Ha rifiutato o non risponde da oltre 30 giorni dopo il report | Esito registrato con il motivo | Non si esce: un nuovo contatto riparte da prospect |

## Misure

- **Primo utilizzo**: giorni tra l'import del cliente pilota e la prima azione utile. Obiettivo: 7 giorni (task 1.4).
- **Utilizzo a 30 giorni**: quota di clienti pilota con almeno un'azione negli ultimi 30 giorni.
- **Conversione assessment/demo → deal**: clienti attivi sul totale di assessment o demo inviati (task 4.1).

## Regole

1. Ogni cliente pilota ha un solo stato alla volta, aggiornato nella scheda del partner.
2. Il tipo di prodotto e i segmenti dei clienti non si scrivono qui: stanno nella config dell'istanza (`config/company.yaml`).
3. Un cliente pilota senza primo utilizzo dopo 14 giorni è un blocco da segnalare nello `status` del partner.
4. Il deck di kickoff e quello di restituzione dei risultati sono materiali dell'istanza: se non esistono, si preparano dal modello della zona `90-Condivisi`.
