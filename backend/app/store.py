from __future__ import annotations

import os
import time
from pathlib import Path
from uuid import uuid4
from sqlalchemy import (
    JSON,
    Column,
    String,
    Table,
    MetaData,
    create_engine,
    insert,
    select,
    update,
    delete,
    BigInteger,
)
from fastapi import HTTPException

root = Path(os.getenv("SWARM_DATA", ".swarmx"))
root.mkdir(mode=0o700, parents=True, exist_ok=True)
engine = create_engine(os.getenv("DATABASE_URL", f"sqlite:///{root}/workspace.db"))
schema = MetaData()
records = Table(
    "records",
    schema,
    Column("workspace", String, primary_key=True),
    Column("kind", String, primary_key=True),
    Column("id", String, primary_key=True),
    Column("data", JSON, nullable=False),
    Column("sequence", BigInteger, index=True),
)


def uid():
    return uuid4().hex


class Store:
    def __init__(self, workspace: str):
        self.workspace = workspace

    def query(self, kind: str):
        return select(records.c.data).where(
            records.c.workspace == self.workspace, records.c.kind == kind
        )

    def list(
        self, kind: str, limit: int = 100, offset: int = 0, ascending: bool = False
    ) -> list[dict]:
        order = records.c.sequence if ascending else records.c.sequence.desc()
        with engine.connect() as db:
            return list(db.scalars(self.query(kind).order_by(order).limit(limit).offset(offset)))

    def for_run(self, kind: str, execution_id: str) -> list[dict]:
        query = (
            self.query(kind)
            .where(records.c.data["execution_id"].as_string() == execution_id)
            .order_by(records.c.sequence.desc())
        )
        with engine.connect() as db:
            return list(db.scalars(query))

    def get(self, kind: str, id: str) -> dict:
        with engine.connect() as db:
            item = db.scalar(self.query(kind).where(records.c.id == id))
        if item is None:
            raise HTTPException(404, f"Unknown {kind} record")
        return item

    def add(self, kind: str, data: dict) -> dict:
        now = time.time()
        item = {**data, "id": uid(), "created": now, "updated": now, "version": 1}
        with engine.begin() as db:
            self._insert(db, kind, item)
        return item

    def _insert(self, db, kind, item):
        db.execute(
            insert(records).values(
                workspace=self.workspace,
                kind=kind,
                id=item["id"],
                data=item,
                sequence=time.time_ns(),
            )
        )

    def match(self, kind, id):
        return (
            (records.c.workspace == self.workspace)
            & (records.c.kind == kind)
            & (records.c.id == id)
        )

    def save(self, kind: str, item: dict, versioned: bool = False) -> dict:
        with engine.begin() as db:
            if versioned:
                old = db.scalar(self.query(kind).where(records.c.id == item["id"]))
                if not old or old["version"] != item["version"]:
                    raise HTTPException(409, "Refresh before saving")
                self._insert(db, "history/" + kind + "/" + item["id"], {**old, "id": uid()})
                item["version"] += 1
            item["updated"] = time.time()
            if not db.execute(
                update(records).where(self.match(kind, item["id"])).values(data=item)
            ).rowcount:
                raise HTTPException(404, "Record removed")
        return item

    def remove(self, kind: str, id: str):
        with engine.begin() as db:
            db.execute(delete(records).where(self.match(kind, id)))
            db.execute(
                delete(records).where(
                    records.c.workspace == self.workspace,
                    records.c.kind == "history/" + kind + "/" + id,
                )
            )
