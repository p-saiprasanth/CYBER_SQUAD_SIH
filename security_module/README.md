# Cyber Squad — security module prototype

Separate academic security demonstration with authentication, hashing, evidence verification, audit records, rate limiting, and additional experimental security utilities. Design notes are available in [the threat model](docs/threat_model.md) and [audit schema proposal](docs/audit_schema_proposal.md).

## Local smoke test

From this directory in an isolated Python environment:

```bash
python -m pip install -r requirements.txt
python test_api.py
```

The local API smoke test passed using synthetic inputs. Do not run with real records or credentials. The tested [integrated demo](../local_demo/README.md) implements its own local authentication, authorization, CSRF protections, evidence hashing and SQLite audit trail. This separate module is not a production security service or tamper-proof evidence ledger.
