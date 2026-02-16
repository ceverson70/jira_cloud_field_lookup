# Jira Cloud Field Toolkit (Python)

This small toolkit is aimed at Jira **Cloud**.

## What it does
1) **List all fields used in a project** (union across issue types) via the *Create Meta* endpoints.
2) (Optional) **List select-list options** for a custom field once you know its `contextId`.

## Setup
### 1) Create & fill your .env
Copy the example:
```bash
cp .env.example .env
```

Fill in:
- `JIRA_BASE_URL` (e.g. `https://your-domain.atlassian.net`)
- `JIRA_EMAIL` (the email address you use to log in)
- `JIRA_API_TOKEN` (create in Atlassian account security)
- `PROJECT_KEY` (e.g. `ABC`)

### 2) Install deps
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run
### List fields for a project
```bash
python scripts/list_project_fields.py
```

Outputs:
- `out/project_fields.json`
- `out/project_fields.csv`

### List select-list options for a field context (optional)
You need a field ID and a context ID.
```bash
python scripts/list_field_options.py --field-id customfield_12345 --context-id 67890
```

## Notes / gotchas
- The "create meta" endpoints require that the API user has permission to **Create issues** in the project.
- Jira has multiple field IDs formats:
  - System fields: `summary`, `description`, etc.
  - Custom fields: `customfield_12345`
