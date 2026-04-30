"""Core DSAR processor.

Ingest: DSAR email + raw customer-data dump (any format).
Output: GDPR Article 15 response packet (cover letter + structured data + summary).

In v1 the LLM call goes through the unified-router gateway as the
`gdpr-dsar` product (so it's gated by the buyer's ock_xxx key + their plan
quota). This module is the OPERATOR-side processor — the script we run
internally on each ticket to draft the response.

Buyers don't run this code; they pay, drop files, we run this script,
they get the packet.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class DSARTicket:
    """One DSAR processing job."""

    ticket_id: str
    customer_org: str           # the SMB that bought our service
    customer_email: str         # contact at that SMB
    requester_name: str         # the EU data subject
    requester_email: str        # how to deliver the response
    request_text: str           # what they asked for (full DSAR email body)
    data_files: list[Path]      # raw dumps the SMB uploaded
    received_at: datetime
    status: str = "received"    # received|drafting|review|delivered
    notes: list[str] = field(default_factory=list)


# ----- step 1: data ingestion -----

def ingest_data_files(files: list[Path]) -> dict[str, Any]:
    """Read every file the SMB dropped and produce a structured ingest log.

    Each file is parsed by extension; unknown extensions get logged as
    `unstructured` so the operator notes them in the cover letter.
    """
    out: dict[str, Any] = {"files": [], "total_records": 0, "unstructured_files": []}
    for f in files:
        rec = {"path": str(f), "size_bytes": f.stat().st_size, "kind": f.suffix.lower()}
        try:
            if f.suffix.lower() == ".json":
                rec["records"] = _count_json_records(f)
            elif f.suffix.lower() in (".csv", ".tsv"):
                rec["records"] = _count_csv_lines(f)
            elif f.suffix.lower() in (".txt", ".md", ".eml"):
                rec["records"] = 1  # treated as one record
            else:
                rec["kind"] = "unstructured"
                out["unstructured_files"].append(str(f))
                rec["records"] = 1
            out["total_records"] += rec.get("records", 0)
        except Exception as e:  # noqa: BLE001
            rec["error"] = f"{type(e).__name__}: {e}"
        out["files"].append(rec)
    return out


def _count_json_records(p: Path) -> int:
    data = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return len(data)
    if isinstance(data, dict):
        return 1
    return 0


def _count_csv_lines(p: Path) -> int:
    n = 0
    with p.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.strip():
                n += 1
    return max(0, n - 1)  # subtract header


# ----- step 2: categorize via LLM -----

DSAR_SYSTEM_PROMPT = """You are a GDPR data-protection assistant drafting a Data
Subject Access Request response under Article 15. Output ONLY the cover
letter content — no preamble, no markdown headings, no commentary.

Cover letter must:
1. Acknowledge the DSAR received on a specific date
2. Confirm the data subject's identity (paraphrase what was provided)
3. List each category of personal data held, the lawful basis, source,
   retention, and any third-party recipients
4. Explicitly note redactions (third-party PII removed)
5. Inform of right to erasure (Art 17), rectification (Art 16), and
   complaint to supervisory authority (Art 77)
6. Sign off as: "[Customer Org] Data Protection Officer"

Use formal but plain English. No legal jargon the requester wouldn't
understand. Cap at 600 words."""


def build_user_prompt(ticket: DSARTicket, ingest: dict[str, Any]) -> str:
    return f"""Customer (controller): {ticket.customer_org}
DSAR received: {ticket.received_at.isoformat()}
Data subject: {ticket.requester_name} <{ticket.requester_email}>

Original request body:
---
{ticket.request_text}
---

Data dump summary:
- {ingest['total_records']} total records across {len(ingest['files'])} files
- File breakdown: {json.dumps(ingest['files'], default=str)[:1500]}
- Unstructured files (note in letter): {len(ingest['unstructured_files'])}

Draft the cover letter."""


# ----- step 3: assemble packet -----

def assemble_packet(ticket: DSARTicket, cover_letter: str, redacted_data: dict[str, Any], out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "cover_letter.txt").write_text(cover_letter, encoding="utf-8")
    (out_dir / "redacted_data.json").write_text(
        json.dumps(redacted_data, indent=2, default=str), encoding="utf-8"
    )
    summary = {
        "ticket_id": ticket.ticket_id,
        "delivered_at": datetime.now(timezone.utc).isoformat(),
        "customer_org": ticket.customer_org,
        "requester": {"name": ticket.requester_name, "email": ticket.requester_email},
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    return out_dir
