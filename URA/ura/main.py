from __future__ import annotations

import asyncio
import hashlib
import ipaddress
import os
import socket
import uuid
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

import httpx
from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy import DateTime, ForeignKey, JSON, String, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./ura.db")
MAX_DOCUMENT_BYTES = int(os.getenv("URA_MAX_DOCUMENT_BYTES", str(2 * 1024 * 1024)))
FETCH_TIMEOUT = float(os.getenv("URA_FETCH_TIMEOUT_SECONDS", "12"))


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def uid(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex}"


class Base(DeclarativeBase):
    pass


class NodeRow(Base):
    __tablename__ = "ura_nodes"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    kind: Mapped[str] = mapped_column(String(80), index=True)
    value: Mapped[Any] = mapped_column(JSON)
    origin: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class RelationRow(Base):
    __tablename__ = "ura_relations"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    source: Mapped[str] = mapped_column(ForeignKey("ura_nodes.id"), index=True)
    target: Mapped[str] = mapped_column(ForeignKey("ura_nodes.id"), index=True)
    relation: Mapped[str] = mapped_column(String(100), index=True)
    state: Mapped[str] = mapped_column(String(40), default="active")
    evidence: Mapped[list] = mapped_column(JSON, default=list)
    context: Mapped[list] = mapped_column(JSON, default=list)
    origin: Mapped[dict] = mapped_column(JSON, default=dict)
    confidence: Mapped[float | None] = mapped_column(nullable=True)
    causal_status: Mapped[str] = mapped_column(String(40), default="untested")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ActivationRow(Base):
    __tablename__ = "ura_activations"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    process: Mapped[str] = mapped_column(String(160), index=True)
    state: Mapped[str] = mapped_column(String(40), index=True)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class EventRow(Base):
    __tablename__ = "ura_events"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    event: Mapped[str] = mapped_column(String(100), index=True)
    subject_id: Mapped[str] = mapped_column(String(100), index=True)
    data: Mapped[dict] = mapped_column(JSON)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


engine = create_async_engine(DATABASE_URL, pool_pre_ping=True)
Session = async_sessionmaker(engine, expire_on_commit=False)
app = FastAPI(title="Unified Relation API", version="0.2.0")
_subscribers: set[asyncio.Queue] = set()


async def publish(event: dict) -> None:
    for queue in tuple(_subscribers):
        try:
            queue.put_nowait(event)
        except asyncio.QueueFull:
            # Slow clients can reconnect and recover from the durable event log.
            pass


async def record(session, event: str, subject_id: str, data: dict) -> dict:
    item = {
        "id": uid("evt"),
        "event": event,
        "subject_id": subject_id,
        "data": data,
        "timestamp": utcnow().isoformat(),
    }
    session.add(EventRow(
        id=item["id"], event=event, subject_id=subject_id,
        data=data, timestamp=datetime.fromisoformat(item["timestamp"])
    ))
    await session.flush()
    return item


@app.on_event("startup")
async def startup() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/health")
async def health():
    async with Session() as session:
        await session.execute(select(1))
    return {"status": "ok", "service": "ura", "version": "0.2.0"}


class NodeIn(BaseModel):
    id: str | None = None
    kind: str
    value: Any
    origin: dict = Field(default_factory=dict)


class RelationIn(BaseModel):
    source: str
    target: str
    relation: str
    state: str = "active"
    evidence: list = Field(default_factory=list)
    context: list = Field(default_factory=list)
    origin: dict = Field(default_factory=dict)
    confidence: float | None = None
    causal_status: str = "untested"


class ActivationIn(BaseModel):
    id: str | None = None
    process: str
    state: str = "active"
    payload: dict = Field(default_factory=dict)


class IngestIn(BaseModel):
    url: HttpUrl
    kind: str = "web_source"
    context: dict = Field(default_factory=dict)


class VerifyIn(BaseModel):
    node_id: str
    expected_sha256: str | None = None


class CausalTestIn(BaseModel):
    relation_id: str
    intervention: dict
    observed_effect: dict | None = None
    method: str
    outcome: str = "inconclusive"


async def assert_public_http_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise HTTPException(400, "Only absolute HTTP(S) URLs are accepted")
    try:
        addresses = await asyncio.to_thread(
            socket.getaddrinfo, parsed.hostname, parsed.port or (443 if parsed.scheme == "https" else 80)
        )
    except socket.gaierror:
        raise HTTPException(400, "Host could not be resolved")
    for item in addresses:
        address = ipaddress.ip_address(item[4][0])
        if not address.is_global:
            raise HTTPException(400, "Non-public network destinations are blocked")


@app.post("/v1/nodes")
async def create_node(item: NodeIn):
    node_id = item.id or uid("node")
    async with Session() as session:
        if await session.get(NodeRow, node_id):
            raise HTTPException(409, "Node already exists")
        row = NodeRow(id=node_id, kind=item.kind, value=item.value, origin=item.origin)
        session.add(row)
        await record(session, "node.created", node_id, item.model_dump())
        await session.commit()
        await publish({"id": uid("evt-pub"), "event": "node.created", "subject_id": node_id,
                       "data": item.model_dump(), "timestamp": utcnow().isoformat()})
        return {"id": node_id, "kind": item.kind, "value": item.value, "origin": item.origin}


@app.post("/v1/relations")
async def create_relation(item: RelationIn):
    async with Session() as session:
        if not await session.get(NodeRow, item.source) or not await session.get(NodeRow, item.target):
            raise HTTPException(404, "Both relation endpoints must exist")
        rid = uid("rel")
        row = RelationRow(id=rid, **item.model_dump())
        session.add(row)
        await record(session, "relation.created", rid, item.model_dump())
        await session.commit()
        return {"id": rid, **item.model_dump()}


@app.post("/v1/relations/query")
async def query_relations(node_id: str, depth: int = Query(1, ge=1, le=5)):
    async with Session() as session:
        if not await session.get(NodeRow, node_id):
            raise HTTPException(404, "Unknown node")
        seen, frontier, edges = {node_id}, {node_id}, []
        for _ in range(depth):
            if not frontier:
                break
            rows = (await session.execute(
                select(RelationRow).where(
                    (RelationRow.source.in_(frontier)) | (RelationRow.target.in_(frontier))
                )
            )).scalars().all()
            next_frontier = set()
            for row in rows:
                edges.append(row)
                next_frontier.update({row.source, row.target} - seen)
            seen.update(next_frontier)
            frontier = next_frontier
        node_rows = (await session.execute(select(NodeRow).where(NodeRow.id.in_(seen)))).scalars().all()
        return {
            "nodes": [{"id": n.id, "kind": n.kind, "value": n.value, "origin": n.origin} for n in node_rows],
            "relations": [{"id": r.id, "source": r.source, "target": r.target,
                           "relation": r.relation, "state": r.state, "evidence": r.evidence,
                           "context": r.context, "origin": r.origin, "confidence": r.confidence,
                           "causal_status": r.causal_status} for r in edges]
        }


@app.get("/v1/graph/{node_id}")
async def get_graph(node_id: str):
    return await query_relations(node_id=node_id, depth=1)


@app.post("/v1/weights/ingest")
async def ingest(item: IngestIn):
    url = str(item.url)
    await assert_public_http_url(url)
    try:
        async with httpx.AsyncClient(
            timeout=FETCH_TIMEOUT, follow_redirects=False,
            headers={"User-Agent": "URA/0.2 (+source provenance)"}
        ) as client:
            async with client.stream("GET", url) as response:
                if response.is_redirect:
                    raise HTTPException(400, "Redirects are disabled; submit the final public URL")
                response.raise_for_status()
                declared = response.headers.get("content-length")
                if declared and int(declared) > MAX_DOCUMENT_BYTES:
                    raise HTTPException(413, "Document exceeds configured size limit")
                content_type = response.headers.get("content-type", "")
                chunks, total = [], 0
                async for chunk in response.aiter_bytes():
                    total += len(chunk)
                    if total > MAX_DOCUMENT_BYTES:
                        raise HTTPException(413, "Document exceeds configured size limit")
                    chunks.append(chunk)
                body = b"".join(chunks)
                text = body.decode(response.encoding or "utf-8", errors="replace")
    except HTTPException:
        raise
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(502, f"Source retrieval failed: {type(exc).__name__}")
    digest = hashlib.sha256(body).hexdigest()
    node_id = uid("web")
    origin = {
        "type": "web", "url": url, "final_url": str(response.url),
        "retrieved_at": utcnow().isoformat(), "http_status": response.status_code,
        "content_type": content_type, "sha256": digest
    }
    async with Session() as session:
        session.add(NodeRow(id=node_id, kind=item.kind,
                            value={"text": text, "sha256": digest}, origin=origin))
        await record(session, "web.ingested", node_id, {"origin": origin, "context": item.context})
        await session.commit()
    await publish({"id": uid("evt-pub"), "event": "web.ingested", "subject_id": node_id,
                   "data": {"origin": origin, "context": item.context},
                   "timestamp": utcnow().isoformat()})
    return {"node_id": node_id, "origin": origin, "characters": len(text)}


@app.get("/v1/weights/search")
async def weights_search(q: str = Query(..., min_length=1)):
    async with Session() as session:
        rows = (await session.execute(
            select(NodeRow).where(NodeRow.kind.in_(["web_source", "document"]))
        )).scalars().all()
        matches = [n for n in rows if q.casefold() in str(n.value.get("text", "")).casefold()]
        return {"query": q, "results": [
            {"id": n.id, "snippet": n.value["text"][:500], "origin": n.origin}
            for n in matches
        ]}


@app.post("/v1/activation/register")
async def register_activation(item: ActivationIn):
    aid = item.id or uid("act")
    async with Session() as session:
        row = await session.get(ActivationRow, aid)
        if row:
            row.process, row.state, row.payload, row.updated_at = item.process, item.state, item.payload, utcnow()
            event_name = "activation.updated"
        else:
            row = ActivationRow(id=aid, process=item.process, state=item.state, payload=item.payload)
            session.add(row)
            event_name = "activation.registered"
        await record(session, event_name, aid, item.model_dump())
        await session.commit()
        await publish({"id": uid("evt-pub"), "event": event_name, "subject_id": aid,
                       "data": item.model_dump(), "timestamp": utcnow().isoformat()})
        return {"id": aid, "process": item.process, "state": item.state, "payload": item.payload}


@app.websocket("/v1/activation/stream")
async def activation_stream(websocket: WebSocket, since: datetime | None = None):
    await websocket.accept()
    queue: asyncio.Queue = asyncio.Queue(maxsize=256)
    _subscribers.add(queue)
    sent: set[str] = set()
    try:
        # Subscribe before replay so events created during replay are buffered.
        async with Session() as session:
            statement = select(EventRow).order_by(EventRow.timestamp)
            if since is not None:
                statement = statement.where(EventRow.timestamp > since)
            rows = (await session.execute(statement)).scalars().all()
            for row in rows:
                event = {"id": row.id, "event": row.event, "subject_id": row.subject_id,
                         "data": row.data, "timestamp": row.timestamp.isoformat()}
                await websocket.send_json(event)
                sent.add(row.id)
        await websocket.send_json({"event": "stream.ready", "timestamp": utcnow().isoformat()})
        while True:
            event = await queue.get()
            if event["id"] not in sent:
                await websocket.send_json(event)
                sent.add(event["id"])
    except WebSocketDisconnect:
        pass
    finally:
        _subscribers.discard(queue)


@app.post("/v1/evidence/verify")
async def verify_evidence(item: VerifyIn):
    async with Session() as session:
        node = await session.get(NodeRow, item.node_id)
        if not node:
            raise HTTPException(404, "Unknown node")
        actual = node.origin.get("sha256") or node.value.get("sha256")
        expected = item.expected_sha256 or actual
        return {
            "node_id": node.id, "actual_sha256": actual,
            "expected_sha256": expected,
            "byte_identity_verified": bool(actual and expected and actual == expected),
            "publisher_identity_verified": False,
            "truth_verified": False
        }


@app.post("/v1/causality/test")
async def record_causal_test(item: CausalTestIn):
    async with Session() as session:
        relation = await session.get(RelationRow, item.relation_id)
        if not relation:
            raise HTTPException(404, "Unknown relation")
        result = {
            "relation_id": item.relation_id, "method": item.method,
            "intervention": item.intervention, "observed_effect": item.observed_effect,
            "outcome": item.outcome, "recorded_at": utcnow().isoformat()
        }
        relation.evidence = [*relation.evidence, {"causal_test": result}]
        relation.causal_status = "supported" if item.outcome == "effect_observed" else item.outcome
        await record(session, "causality.tested", item.relation_id, result)
        await session.commit()
    await publish({"id": uid("evt-pub"), "event": "causality.tested", "subject_id": item.relation_id,
                   "data": result, "timestamp": utcnow().isoformat()})
    return result


@app.get("/v1/events")
async def list_events(since: datetime | None = None, limit: int = Query(100, ge=1, le=1000)):
    async with Session() as session:
        statement = select(EventRow).order_by(EventRow.timestamp).limit(limit)
        if since is not None:
            statement = statement.where(EventRow.timestamp > since)
        rows = (await session.execute(statement)).scalars().all()
        return [{"id": e.id, "event": e.event, "subject_id": e.subject_id,
                 "data": e.data, "timestamp": e.timestamp.isoformat()} for e in rows]


@app.get("/v1/graph/{node_id}/history")
async def graph_history(node_id: str):
    async with Session() as session:
        rows = (await session.execute(
            select(EventRow).where(
                (EventRow.subject_id == node_id) |
                (EventRow.data.cast(String).contains(node_id))
            ).order_by(EventRow.timestamp)
        )).scalars().all()
        return [{"id": e.id, "event": e.event, "subject_id": e.subject_id,
                 "data": e.data, "timestamp": e.timestamp.isoformat()} for e in rows]
