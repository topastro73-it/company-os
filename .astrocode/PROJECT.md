# company-os

## Vision

company-os è il template pubblico di un sistema operativo aziendale costruito su Claude Code:
un kernel di regole (`CLAUDE.md` e `zones/*/CLAUDE.md`), agenti (`os/agents/`), skill
(`os/skills/`), protocolli e workflow (`os/protocols/`, `os/workflows/`) e la CLI `osctl` che
sincronizza il sistema (master git) con l'operativo (master Drive). È anche il **master del
core comune**: le istanze aziendali derivano da qui le parti condivise e le aggiornano da qui,
senza copiarle a mano.

## Requirements

<!-- One line per requirement. Use stable IDs (REQ-001) so phases can map to them. -->

- REQ-001 Il template resta pubblico e generico: nessun dato aziendale, nome di cliente, persona
  reale o percorso personale nei file versionati.
- REQ-002 Ogni file `.md` di sistema esiste in italiano (file base) e in inglese (`.en.md`) e le
  due versioni restano allineate (`scripts/audit/i18n-parity.py`).
- REQ-003 Ogni modifica a `os/`, `zones/`, `config/`, `CLAUDE.md`, `tools/` ha una voce in
  `system/CHANGELOG.md` e `system/CHANGELOG.en.md` nello stesso commit, con versione semver.
- REQ-004 Un solo master per ogni file: sistema da git verso Drive (`osctl publish`), operativo da
  Drive verso git (`osctl snapshot`), mai in due direzioni sullo stesso file.
- REQ-005 Il core comune (agenti, skill, protocolli, regole del kernel) si distribuisce alle
  istanze da company-os con un meccanismo esplicito (master, manifest, sync), non per copia.
- REQ-006 I guardrail in CI (`.github/workflows/audit.yml`) restano verdi su ogni push e PR.

## Constraints

- Nessun server e nessuna porta: il runtime è Claude Code che legge i file; il codice è Python 3
  stdlib più le librerie Google per Drive, e script bash.
- Le scritture esterne seguono PREPARE → APPROVE → EXECUTE (`os/protocols/external-writes.md`).
- I dati 🔴 non entrano mai nel repo (vedi `.gitignore` e `scripts/audit/secret-scan.sh`).

## Open questions

<!-- Questions a challenge session left open — recorded as open, never filled with a guess. -->

- Il modulo RAG oggi non è in company-os: vive nelle istanze. Va importato qui come master prima
  di estenderne il meccanismo (fase "distribuzione del core")? Da decidere in discuss.
- Formato del manifest del core: lo stesso `MANIFEST` del modulo RAG o uno nuovo? Da decidere in
  discuss.

## Out of scope

- Dati operativi delle istanze (`company/`, `vault/`, `system/wiki/`): hanno il loro master su Drive.
