# Accettazione — Fase 1: distribuzione del core

Checklist per Andrea prima di chiudere la fase. Ogni voce dice da quale stato parte.

- [ ] **Andrea può verificare che company-os è il master del core.**
  Stato di partenza: clone di company-os sul branch della fase, con `tools/core/MANIFEST` generato
  e `config/rag-profile.json` versionato. `python3 tools/core/sync.py --check` esce verde; il
  MANIFEST elenca file di `tools/rag/`, `os/agents/`, `os/skills/`, `os/protocols/` e
  `os/kernel/core.md`, e la sua `# version` è uguale alla voce più recente di
  `system/CHANGELOG.md` (0.11.0).

- [ ] **Andrea può portare il core in un'istanza nuova con un solo comando.**
  Stato di partenza: una cartella vuota con `git init`, un `CLAUDE.md` scritto a mano e un
  `config/rag-profile.json` con `"master": false`. Seguendo solo `os/protocols/sync.md`, lancia
  `--from` puntato al clone di company-os: i file del core arrivano negli stessi percorsi,
  `--check` è verde, `CLAUDE.md` e `config/` restano identici, e un secondo `--from` dice "nessun
  cambiamento".

- [ ] **Andrea può vedere che una modifica a mano al core viene scoperta e che le varianti locali
  no.** Stato di partenza: l'istanza della voce precedente, allineata. Aggiunge una riga a
  `os/kernel/core.md` → `--check` rosso e nomina il file. Mette invece un file in `os/local/` →
  `--check` resta verde e il file finisce in `git status` (non è ignorato).

- [ ] **Andrea può leggere le regole comuni in un file solo.**
  Stato di partenza: branch della fase. `os/kernel/core.md` (e `core.en.md`) contiene le regole
  non negoziabili 1–11 con la numerazione di oggi; `CLAUDE.md` lo richiama con
  `@os/kernel/core.md` e non le ripete. Una sessione Claude Code aperta nel repo risponde ancora con
  la prima riga `🟣 **[Claude]**`.

- [ ] **Andrea può fare un export del template senza che il core ci passi dentro.**
  Stato di partenza: un'istanza finta con `config/export.yaml` copiato dall'esempio e puntato a una
  copia temporanea di company-os; nell'istanza è stato modificato un protocollo del core e un file
  non core. `osctl export-template` in dry-run elenca il file non core e nessun file del core.

- [ ] **Andrea può capire dal workflow cosa succederà ogni notte in un'istanza.**
  Stato di partenza: branch della fase con `.github/workflows/core-sync.yml`. Il file ha trigger
  notturno e manuale, non usa segreti oltre `GITHUB_TOKEN`, apre la PR "core vX.Y.Z" solo se il sync
  ha cambiato qualcosa, la unisce solo dopo che `audit.yml` (con lo step `--check`) è passato sul
  branch della PR, e non gira su company-os stesso. La nota di migrazione nel changelog 0.11.0 dice
  quali passi una tantum servono alle istanze esistenti.

- [ ] **Andrea può vedere la CI verde.**
  Stato di partenza: branch della fase spinto su GitHub. Il run di `system-audit` è verde, compresi
  lo step del core e i test `test_core_sync.py`.
