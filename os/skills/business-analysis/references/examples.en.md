# Generic examples

Worked examples for the techniques in `SKILL.en.md`. The entities are placeholders (`ParentEntity`,
`Child`, `SubEntity`): replace them with those of the domain you are analysing.

## Business rule questions

- Are there limits? «max 100 records per user»
- Are there exceptions to the rules? «except for Tier 1 customers»
- Are there validations? «field X is required if Y»
- Are there calculations? «price = base × quantity × discount»
- Are there states and transitions? «from draft to approved to active»

## «What if...» scenarios

- «What if the user enters wrong data?»
- «What if the system is offline?»
- «What if there are 1000 records instead of 10?»
- «What if the customer wants to customize X?»
- «What if the user does not complete the process?»

## Worked data model: Child

### Fields

| Field | Type | Required | Values | Source | Notes |
|-------|------|----------|--------|--------|-------|
| id | UUID | Yes | auto-generated | System | PK |
| name | Text | Yes | max 100 chars | User | |
| status | Enum | Yes | draft/active/suspended | System | Default: draft |
| parent_id | FK → ParentEntity | Yes | | Relationship | |
| created_at | DateTime | Yes | | System | |
| score | Integer | No | 0-100 | Calculated | Average of the checks |

### Relationships

| Relationship | Type | With | Notes |
|--------------|------|------|-------|
| Belongs to | N:1 | ParentEntity | Each record has only one parent |
| Has many | 1:N | SubEntity | Sub-entity history |

### Diagram

```mermaid
erDiagram
    PARENT ||--o{ CHILD : "manages"
    CHILD ||--o{ SUBENTITY : "has"
    CHILD {
        uuid id PK
        string name
        enum status
        int score
    }
```

### Business rules

- Status can go from draft to active only if the activation condition is met
- Score is recalculated when one of the checks that make it up changes
- A record cannot be deleted if it has active associated items
