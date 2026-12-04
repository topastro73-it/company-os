---
name: notebooklm-research
description: "IT: Dà agli agenti accesso a basi documentali su Google NotebookLM tramite MCP, per interrogare specifiche, norme, documentazione tecnica, documenti per la due diligence e report di mercato con risposte ancorate alle fonti e citazioni. Definisce il flusso scegli, chiedi, usa, i profili di configurazione, le regole di sicurezza e il comportamento quando il server non risponde. Usala per ricerca documentale e per preparare riunioni. EN: Gives agents access to document knowledge bases on Google NotebookLM through MCP, to query specifications, regulations, technical documentation, due diligence documents and market reports with source-grounded answers and citations. It defines the select, ask, use flow, the configuration profiles, the safety rules and the behaviour when the server does not respond. Use it for document research and meeting preparation."
ambito: strumenti
---

# Skill: NotebookLM Research

## Purpose

Give agents access to document knowledge bases on Google NotebookLM through MCP. NotebookLM lets you upload documents (PDF, websites, YouTube, Google Docs) and query them with source-grounded answers and citations.

Main use cases:
- **Document research**: query specifications, regulations and technical documentation uploaded to NotebookLM
- **Due diligence**: analysis of investor documents, contracts, market reports
- **Cross-document synthesis**: answers that combine information from several uploaded sources
- **Meeting preparation**: briefings based on the relevant documents

## Who uses it and for what

| Agent | Main use | Typical notebooks |
|-------|----------|-------------------|
| **CEO** | Investor due diligence, market research, board preparation | Market research, investor documents, board materials |
| **Product** | Technical specifications, competitor documentation, industry standards | Product docs, competitor analysis, standards |
| **CTO** | Technical documentation, architecture, RFCs | Technical docs, architecture specs, security standards |
| **Chief of Staff** | Cross-functional reports, company policies, strategic materials | Company policies, strategic docs, meeting notes |
| **Sales** | Prospect documentation, case studies, tender materials | Prospect research, case studies, tender materials |
| **Compliance** | Regulations, contract templates, compliance frameworks | Regulations (for example NIS2, GDPR), contract templates, compliance docs |

## MCP tools

### Read (read-only, no approval)

| Tool | Use |
|------|-----|
| `ask_question` | Queries the selected notebook, with source-grounded answers and citations |
| `get_health` | Checks the state of the MCP server |
| `list_notebooks` | Lists the notebooks saved in the local library |
| `select_notebook` | Selects the active notebook for questions |
| `get_notebook` | Details of the current notebook |
| `search_notebooks` | Searches notebooks by tag or keyword |
| `get_library_stats` | Library usage statistics (full profile only) |

### Write (with approval)

| Tool | Use |
|------|-----|
| `setup_auth` | Google authentication through the browser, done once |
| `list_sessions` | Shows the active authentication sessions |
| `add_notebook` | Saves a NotebookLM link in the local library with tags and description |
| `update_notebook` | Edits a notebook's metadata (tags, description) |
| `remove_notebook` | Removes a notebook from the library (full profile only) |

Writes touch the local library and the Google account: ask for human approval before each one, as set out in `os/protocols/external-writes.md`.

## Flow: SELECT → ASK → USE

### 1. SELECT: choose the notebook

```
list_notebooks          → see all available notebooks
search_notebooks        → search by tag or keyword
select_notebook         → activate the notebook for questions
```

### 2. ASK: query

```
ask_question            → ask the active notebook
                          Answers include citations from the source documents
```

### 3. USE: use the result

- Synthesise the answer in the agent's context
- **Never copy whole answers**: use summaries and key insights
- Cite the source: «From NotebookLM [notebook name]: ...»

## Configuration profiles

| Profile | Available tools | Recommended use |
|---------|-----------------|-----------------|
| `minimal` | 5 tools (questions only) | Quick read-only consultation |
| `standard` | 10 tools (questions + library) | Daily use, **recommended profile** |
| `full` | 16 tools (everything, including admin) | First setup and maintenance |

Configuration:
```bash
npx notebooklm-mcp config set profile standard
```

## Initial setup

1. **Authentication**: run `setup_auth`, the browser opens for Google login
2. **Create the notebooks** on notebooklm.google.com and upload the documents
3. **Add to the library**: `add_notebook` with link, tags and description
4. **Test**: `select_notebook` → `ask_question`

**Recommendation**: use a Google account dedicated to automation.

## Safety rules (MANDATORY)

1. **Never save whole answers in the repo**: only summaries and key insights
2. **Never sensitive data in versioned files**: amounts, personal data and NDA content stay in the notebook; 🔴 data is not uploaded to NotebookLM without an explicit decision by the CEO
3. **Cite the source**: when you use information from NotebookLM, name the source notebook
4. **Dedicated account**: use a Google account separate from the main personal or company one
5. **No credentials on NotebookLM**: notebooks can be shared, do not upload files with tokens or passwords

## Where the data lives

| Data | Location |
|------|----------|
| Notebooks and documents | notebooklm.google.com (Google cloud) |
| Local library (metadata) | The MCP server's configuration folder, on the user's computer |
| MCP configuration | The MCP client's configuration file (not versioned) |
| Outputs used by agents | Synthesised in the documents of the relevant zone (never raw) |

## Integration with the operating rhythm

The rhythm is described in the `operating-rhythm` skill.

- **Daily**: not required by default
- **Weekly**: consult the market and competitor notebooks for the weekly review
- **Monthly**: due diligence on investor documents before the board; review of regulations and compliance (for example NIS2, GDPR) if there are updates

## Graceful degradation if the MCP does not respond

If the NotebookLM MCP server is unavailable (expired authentication, no browser, network):
- **Report** to the CEO which function is missing
- **Carry on** with the data available in the zones
- **Do not block** the work: notebooks are extra context, not a primary source
