# /admin rollback — Ripristino dei file di sistema a un tag

## Scopo
Riportare i **soli file di sistema** allo stato di un tag. Attua la sezione "Rollback" di
`os/protocols/changelog.md`: lì sono l'elenco dei percorsi di sistema e ciò che non si ripristina
mai; questo comando non lo ripete e non ne aggiunge.

## Input
- `list`, oppure un tag `vX.Y.Z`. Opzionale: il motivo del rollback.

## Passi
1. **`list`**: elenca i tag di versione con data e messaggio
   (`git for-each-ref --sort=-creatordate --format='%(refname:short) | %(creatordate:short) | %(subject)' refs/tags`,
   solo `v*`) e fermati.
2. **Verifica** che il tag esista e che il repo sia pulito; altrimenti fermati e dillo.
3. **PREPARE**: mostra il diff tra HEAD e il tag **limitato ai percorsi di sistema** del protocollo
   (`git diff --stat <tag> HEAD -- <percorsi di sistema>`): file che tornano indietro, file aggiunti
   dopo il tag che verrebbero rimossi, file rimossi dopo il tag che tornerebbero. Elenca i file aggiunti
   dopo il tag (`git diff --name-status --diff-filter=A <tag> HEAD -- <percorsi di sistema>`): il
   checkout non li toglie, quindi li rimuove l'EXECUTE solo con l'approvazione. Dichiara che
   `company/`, `vault/`, `system/wiki/`, la config reale (gitignorata) e il changelog storico restano
   come sono.
4. **APPROVE**: richiedi conferma esplicita al founder, con il tag nel testo della conferma. Nessun'altra
   risposta vale.
5. **EXECUTE**: `git checkout <tag> -- <percorsi di sistema>`, poi `git rm` dei file aggiunti dopo il tag
   elencati in PREPARE e approvati (il checkout non li rimuove), poi **un commit nuovo**
   (`[admin] system: rollback a vX.Y.Z`). Mai `git reset --hard`, mai `--force`, mai riscrivere la storia:
   il punto precedente resta raggiungibile dal commit di prima.
6. **Changelog**: nello stesso commit, una voce `change` in testa a `system/CHANGELOG.md` e
   `system/CHANGELOG.en.md` ("rollback a vX.Y.Z", motivo, SHA del tag). Le voci storiche non si toccano.
7. **Dopo**: proponi `/admin publish` per distribuire il ritorno su Drive. Nelle istanze avvisa che i
   file del core tornano alla versione del master al prossimo pull (`os/protocols/sync.md`): per
   mantenere il rollback bisogna fermare il pull o tornare a un master con quella versione.

## Formato output (in chat)
```
Rollback — {data}
Da: {versione corrente} → a: {vX.Y.Z} · File ripristinati: {n} · rimossi: {n} · tornati: {n}
Invariati: dati e config reale · Commit: {SHA breve}
```

## Cosa non fa
- Non tocca dati operativi, config reale, wiki e storia del changelog.
- Non cancella né sposta tag, non pubblica su Drive, non fa push senza che il founder lo chieda.
- Non è `/admin checkpoint` (che crea i punti di ritorno) né `/admin changelog` (che registra le
  modifiche in avanti).

## Destinazione
Un commit nuovo sul ramo corrente (file di sistema + voce `change` nei due changelog). Nessun altro file.

## Handoff
Distribuzione → `/admin publish` · impatto operativo del ritorno → `ceo`.
