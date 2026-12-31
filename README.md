# Bloom Financial Communication

Bloom · Phase 1 · Module 19 · API v1

Stores immutable messages in one shared team room per company with author, timestamp and optional reply. Readers can view all rooms. Editors and administrators can post. Replies require a saved parent in the same room. Use the gateway for human users so the server supplies the author. No external messaging is performed.

## Import from another project

Run `python -m pip install .` in this checkout. The library requires Python 3.11+ and Pydantic. It imports no other Bloom repository.

```python
import json
from importlib.resources import files
from bloom_financial_communication import run, Record

rows = json.loads(
    files("bloom_financial_communication")
    .joinpath("sample.json")
    .read_text(encoding="utf-8")
)
print(run(rows))
print(Record.model_json_schema())
```

Use `run(records)` with 1–5,000 dictionaries. It validates, normalizes timestamps, removes exact duplicates, orders by publication time and computes the summary. For updates to the same entity and UID, send one version per batch. No server or database is required for the Python call.

## Standalone service

In a fresh environment run `python -m pip install -r requirements.txt`, then `python -m unittest discover -s tests -v`. Start the service from this directory.

```sh
export SERVICE_KEY="$(python -c 'import secrets;print(secrets.token_urlsafe(40))')"
export DEMO=1
export MODULE_DB=data/demo.db
python -m bloom_financial_communication
```

PowerShell equivalent

```powershell
$env:SERVICE_KEY = python -c "import secrets;print(secrets.token_urlsafe(40))"
$env:DEMO = "1"
$env:MODULE_DB = "data/demo.db"
python -m bloom_financial_communication
```

The server binds to `127.0.0.1:8319`. Set `PORT` to change it. Check `GET /healthz` for module identity. In a private application, configure a durable random service key, set `DEMO=0`, and use a separate database for real data. Keep the service on a private network.

| Endpoint | Operation |
| --- | --- |
| GET /v1/schema | Record JSON schema |
| POST /v1/ingest | Atomically validate and save a JSON array |
| GET /v1/view | Return records and summary with optional entity, limit and offset |

Send `Authorization: Bearer <SERVICE_KEY>` for all data endpoints. The maximum page size is 5,000. Aggregates cover the returned page. The REST wrapper in `runtime.py` ships with this package so you can deploy it independently. Domain changes normally belong in `domain.py`.

## Posting to the gateway

Use `POST /api/v1/messages` with a user bearer token and a body such as `{"entity":"IN-0001","text":"Please check the release date."}`. Include `reply_to` for a reply. The private service key is reserved for trusted server processes. It grants full access to the local datastore through the service.

## One fictional record

```json
{
  "uid": "demo-19-1",
  "entity": "IN-0001",
  "at": "2026-12-30T11:30:00+05:30",
  "source": "Team",
  "author": "Dev",
  "text": "Has the latest TRIVA disclosure been checked against last quarter?"
}
```

All input timestamps must include a UTC offset. A source URL is optional. Use the same stable company IDs as the central directory. Economic series use country codes. Keep real records and credentials out of commits.

## Delivery

Pull requests and pushes to main run tests and build a wheel and Docker image. A version tag such as `v0.1.0` also triggers image publication to GitHub Container Registry when the repository has the required permissions. Docker listens on internal port 8300. Mount persistent writable storage at `/state`. See the infrastructure repository for gateway configuration.
