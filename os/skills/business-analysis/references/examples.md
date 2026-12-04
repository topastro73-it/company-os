# Esempi generici

Esempi compilati per le tecniche di `SKILL.md`. Le entità sono segnaposto (`ParentEntity`,
`Child`, `SubEntity`): sostituiscile con quelle del dominio che stai analizzando.

## Domande sulle regole di business

- Ci sono limiti? «max 100 record per utente»
- Ci sono eccezioni alle regole? «tranne per i clienti Tier 1»
- Ci sono validazioni? «il campo X è obbligatorio se Y»
- Ci sono calcoli? «il prezzo = base × quantità × sconto»
- Ci sono stati e transizioni? «da bozza ad approvato ad attivo»

## Scenari «E se...»

- «E se l'utente inserisce dati sbagliati?»
- «E se il sistema è offline?»
- «E se ci sono 1000 record invece di 10?»
- «E se il cliente vuole personalizzare X?»
- «E se l'utente non completa il processo?»

## Data model compilato: Child

### Campi

| Campo | Tipo | Obbligatorio | Valori | Fonte | Note |
|-------|------|-------------|--------|-------|------|
| id | UUID | Sì | auto-generato | Sistema | PK |
| name | Testo | Sì | max 100 char | Utente | |
| status | Enum | Sì | draft/active/suspended | Sistema | Default: draft |
| parent_id | FK → ParentEntity | Sì | | Relazione | |
| created_at | DateTime | Sì | | Sistema | |
| score | Integer | No | 0-100 | Calcolato | Media dei check |

### Relazioni

| Relazione | Tipo | Con | Note |
|-----------|------|-----|------|
| Appartiene a | N:1 | ParentEntity | Ogni record ha un solo parent |
| Ha molti | 1:N | SubEntity | Storico delle sub-entità |

### Diagramma

```mermaid
erDiagram
    PARENT ||--o{ CHILD : "gestisce"
    CHILD ||--o{ SUBENTITY : "ha"
    CHILD {
        uuid id PK
        string name
        enum status
        int score
    }
```

### Regole di business

- Lo status può passare da draft ad active solo se la condizione di attivazione è soddisfatta
- Lo score viene ricalcolato quando cambia uno dei check che lo compongono
- Un record non può essere eliminato se ha elementi attivi associati
