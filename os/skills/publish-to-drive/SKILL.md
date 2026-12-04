---
name: publish-to-drive
description: "IT: Guida la condivisione verso terzi (commercialista, partner, consulenti, auditor) di un output tramite Google Drive, rispettando il modello a zone: Drive è il master delle zone operative, le zone git verso Drive si pubblicano con osctl publish. Ogni scrittura esterna segue preparazione, approvazione ed esecuzione, con un cancello di privacy che nel dubbio non pubblica. Usala quando un output deve uscire verso una persona esterna. EN: Guides sharing an output with third parties (accountant, partners, advisors, auditors) through Google Drive, following the zone model: Drive is the master of the operational zones, git-to-Drive zones are published with osctl publish. Every external write follows prepare, approve and execute, with a privacy gate that does not publish when in doubt. Use it when an output has to reach an external person."
ambito: strumenti
---

# Skill: Publish to Drive

## Scopo

Condividere con un **terzo** (commercialista, partner, consulente, auditor: persone esterne che non usano git) un output, in modo controllato e **a senso unico**. È una scrittura verso l'esterno: segue sempre `os/protocols/external-writes.md` (PREPARE → APPROVE → EXECUTE) e passa dal cancello di privacy qui sotto.

Questa skill **non** serve a far vedere un output a chi lo ha prodotto: quello arriva subito in chat e nella zona di lavoro. Si pubblica solo quando il destinatario è un'altra persona.

## Come sono fatte le zone

L'accesso lo decide l'ACL Drive della zona (`config/acl.yaml`, protocollo `os/protocols/zones-and-permissions.md`), non questa skill. Ogni zona ha una direzione di sync:

| Tipo di zona | Master | Come si pubblica |
|---|---|---|
| `drive_master` (direzione, commerciale, clienti, prodotto, finance, compliance, marketing…) | **Drive**. In `company/<zona>/` c'è lo snapshot (`osctl snapshot`) | La copia per un terzo va nella **sottocartella della zona pensata per lui** (per esempio `per-commercialista/`, `evidence/`), dove l'ACL aggiunge solo quel lettore. Non si crea una copia fuori zona e non si allarga mai l'accesso |
| `git_to_drive` (`_os`, `shared`) | **git** | `osctl publish`: il repo è la fonte, Drive è la copia di sola lettura |

Regole che ne derivano:
- **Una sola direzione**: dal master alla copia, mai il contrario. Le correzioni fatte da un terzo sulla copia si riportano a mano nel master.
- **Mai aggirare l'ACL «per comodità»**: non duplicare un contenuto in una zona più larga di quella d'origine.
- **Il master non si tocca**: si pubblica una copia, non si sposta né si modifica l'originale.

## Cancello di privacy (OBBLIGATORIO, fail-closed)

Prima di pubblicare **qualsiasi** file, leggi il tier nel frontmatter (`tier:`):

| Tier | Pubblicabile? | Come |
|------|---------------|------|
| 🟢 PUBLIC | sì | direttamente |
| 🟡 INTERNAL | solo **redatto** | pseudonimizza i nomi dei clienti (iniziali e ruolo), togli dati personali e numeri sensibili, poi pubblica la copia redatta |
| 🔴 RESTRICTED | **mai** | bloccato: contratti firmati, cap table, IBAN, codici fiscali e partite IVA, bilanci non pubblici, compensi non escono mai |

**Fail-closed**: la pubblicazione verso un terzo non si ritira, quindi il cancello non lascia passare nel dubbio. Se un file **non ha un tier esplicito**, **non si pubblica**: chiedi al CEO di classificarlo (o classificalo tu e fatti confermare) prima di procedere. Non applicare il valore predefinito 🟡 dell'uso interno: un file non classificato può essere 🔴. Anche un tier incerto, una zona di origine che non riconosci o una destinazione non prevista dall'ACL vogliono dire **non pubblicare e chiedere**.

Le regole sui dati personali sono nel protocollo `os/protocols/zones-and-permissions.md` (sezione PII). Le copie redatte si tengono in un'area di lavoro locale non versionata (`local/`) e **non si committano mai**.

## Comandi

- `publish <percorso>`: pubblica un file o una cartella (dopo il cancello di privacy)
- `publish --session`: propone i file 🟢/🟡 nuovi o modificati nella sessione, per approvazione
- `publish --status`: mostra cosa è già stato pubblicato e quando, dai file in `publish-done/`

## Flusso: GATE → PREPARE → APPROVE → EXECUTE

### 1. GATE: filtra per tier
- Scarta i 🔴. Segna i 🟡 da redigere. Tieni i 🟢.
- I file senza tier esplicito vanno in un elenco «da classificare» e non proseguono.
- Per i 🟡 produci la copia redatta nell'area locale non versionata.

### 2. PREPARE: scrivi il file di approvazione
Crea `company/{zona}/publish-pending/YYYY-MM-DD-publish.md` con `system: drive-publish` e `status: pending`, nel formato del protocollo. Ogni riga dice: file di origine, tier, se è redatto, destinatario, cartella Drive di destinazione. Il file deve bastare a valutare l'azione senza aprire Drive. I file «da classificare» e quelli scartati compaiono in un elenco a parte, con il motivo.

### 3. APPROVE: attendi l'ok umano
Esecuzione solo dopo un'approvazione esplicita sul file specifico. Un «ok» generico su altro non vale. Se il file ha più di 7 giorni, riconferma i dati. L'approvazione parziale vale per le righe rimaste.

### 4. EXECUTE: carica (a senso unico)
- Zone `git_to_drive`: `osctl publish --dry-run --only <percorso>` per vedere cosa caricherebbe, poi `osctl publish --only <percorso>` dopo l'approvazione.
- Zone `drive_master`: carica la copia nella sottocartella del terzo con il connettore Drive. Se il connettore non è disponibile, il file resta pronto in `publish-pending/` e lo segnali: nessun upload manuale non tracciato.
- Segna l'esito di ogni riga nel file (`→ done` con il nome del file su Drive, oppure l'errore), poi `status: executed` e spostalo in `publish-done/`. Quel registro alimenta `publish --status`.
- Non rileggere mai nel repo le modifiche fatte dal terzo sulla copia.

## Configurazione

- Credenziali e identificativi delle cartelle Drive vivono in `.env` e in `config/acl.yaml` (non versionati), mai nel testo di una skill o in un commit.
- Le cartelle di destinazione per i terzi sono quelle dichiarate nelle sottozone di `config/acl.yaml`.

## Regole di sicurezza (OBBLIGATORIE)

1. **Mai 🔴 su Drive verso un terzo**: il cancello non è opzionale.
2. **🟡 solo redatti**: pseudonimizza prima di pubblicare.
3. **Nel dubbio, non si pubblica**: tier mancante, zona incerta o destinazione non prevista = ci si ferma e si chiede.
4. **A senso unico**: dal master alla copia, mai il contrario.
5. **Mai senza approvazione** sul file di approvazione.
6. **Le copie redatte restano locali**, mai committate.
7. **Template pubblico**: nessun token reale, nessun identificativo di cartella reale, nessun nome di terzo.
