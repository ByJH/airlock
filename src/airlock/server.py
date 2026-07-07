"""Minimal HTTP surface for Airlock, for the Cloud Run deploy story.

Exposes the audit as a JSON endpoint so a CI step, a bot, or another agent can
gate an install over the network. Run locally with:

    uvicorn airlock.server:app --reload

Scope note: a hosted deployment should audit an uploaded artifact or a vetted
URL, not an arbitrary server-side path, and should run the sandbox trial on a
worker that has Docker access. This endpoint runs the scan and the judge; set
sandbox=true only where the host can detonate safely.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from airlock.pipeline import audit

app = FastAPI(title="Airlock", version="0.1.0")


class AuditRequest(BaseModel):
    path: str
    use_llm: bool = True
    use_sandbox: bool = False


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/audit")
def audit_endpoint(req: AuditRequest) -> dict:
    try:
        card = audit(req.path, use_llm=req.use_llm, use_sandbox=req.use_sandbox)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return card.to_dict()
