from __future__ import annotations

import os
from typing import Any

import pymysql
from pymysql.cursors import DictCursor

from .AbstractBaseDataService import AbstractBaseDataService


class MySQLDataService(AbstractBaseDataService):
    """MySQL-backed data service.

    Required config keys:
      - table_name: str
      - primary_key_field: str | list[str]   (list for composite PK)
      - allowed_columns: list[str]           (whitelist for identifier safety)

    Optional config keys (else read from env DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME):
      - host, port, user, password, database
    """

    def __init__(self, config: dict) -> None:
        super().__init__(config)
        self._table = str(config["table_name"])
        pk = config["primary_key_field"]
        self._pk_fields: list[str] = [pk] if isinstance(pk, str) else list(pk)
        self._allowed_columns = set(config["allowed_columns"])

        self._conn_params = {
            "host": config.get("host", os.getenv("DB_HOST", "localhost")),
            "port": int(config.get("port", os.getenv("DB_PORT", "3306"))),
            "user": config.get("user", os.getenv("DB_USER", "root")),
            "password": config.get("password", os.getenv("DB_PASSWORD", "")),
            "database": config.get("database", os.getenv("DB_NAME", "classicmodels")),
            "cursorclass": DictCursor,
            "autocommit": True,
        }

    def _connect(self):
        return pymysql.connect(**self._conn_params)

    def _check_columns(self, cols) -> None:
        bad = [c for c in cols if c not in self._allowed_columns]
        if bad:
            raise ValueError(f"Disallowed column(s): {bad}")

    def _pk_to_dict(self, primary_key: Any) -> dict:
        if isinstance(primary_key, dict):
            d = primary_key
        elif len(self._pk_fields) == 1:
            d = {self._pk_fields[0]: primary_key}
        else:
            raise ValueError(
                f"Composite key requires dict with fields {self._pk_fields}"
            )
        missing = [f for f in self._pk_fields if f not in d]
        if missing:
            raise ValueError(f"Missing key field(s): {missing}")
        return {f: d[f] for f in self._pk_fields}

    def _where_pk(self, pk_dict: dict) -> tuple[str, list]:
        clauses = " AND ".join(f"`{f}` = %s" for f in self._pk_fields)
        values = [pk_dict[f] for f in self._pk_fields]
        return clauses, values

    def retrieveByPrimaryKey(self, primary_key) -> dict:
        pk_dict = self._pk_to_dict(primary_key)
        where, values = self._where_pk(pk_dict)
        sql = f"SELECT * FROM `{self._table}` WHERE {where} LIMIT 1"
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(sql, values)
            row = cur.fetchone()
        return dict(row) if row else {}

    def retrieveByTemplate(self, template: dict) -> list[dict]:
        template = template or {}
        self._check_columns(template.keys())
        if template:
            where = " AND ".join(f"`{k}` = %s" for k in template.keys())
            sql = f"SELECT * FROM `{self._table}` WHERE {where}"
            values = list(template.values())
        else:
            sql = f"SELECT * FROM `{self._table}`"
            values = []
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(sql, values)
            rows = cur.fetchall()
        return [dict(r) for r in rows]

    def create(self, payload: dict) -> str:
        if not payload:
            raise ValueError("Empty payload")
        cols = [c for c, v in payload.items() if v is not None]
        self._check_columns(cols)
        placeholders = ", ".join(["%s"] * len(cols))
        col_list = ", ".join(f"`{c}`" for c in cols)
        sql = f"INSERT INTO `{self._table}` ({col_list}) VALUES ({placeholders})"
        values = [payload[c] for c in cols]
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(sql, values)
            last_id = cur.lastrowid
        # Prefer supplied PK; fall back to autoincrement id (single-pk tables only).
        if len(self._pk_fields) == 1 and payload.get(self._pk_fields[0]) is not None:
            return str(payload[self._pk_fields[0]])
        if len(self._pk_fields) == 1 and last_id:
            return str(last_id)
        # Composite PK: return concatenated key
        return ",".join(f"{f}={payload[f]}" for f in self._pk_fields if f in payload)

    def updateByPrimaryKey(self, primary_key, payload: dict) -> int:
        pk_dict = self._pk_to_dict(primary_key)
        # Don't allow PK fields in the SET clause.
        update_cols = [c for c in payload.keys() if c not in self._pk_fields]
        self._check_columns(update_cols)
        if not update_cols:
            return 0
        set_clause = ", ".join(f"`{c}` = %s" for c in update_cols)
        where, where_values = self._where_pk(pk_dict)
        sql = f"UPDATE `{self._table}` SET {set_clause} WHERE {where}"
        values = [payload[c] for c in update_cols] + where_values
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(sql, values)
            return cur.rowcount

    def deleteByPrimaryKey(self, primary_key) -> int:
        pk_dict = self._pk_to_dict(primary_key)
        where, values = self._where_pk(pk_dict)
        sql = f"DELETE FROM `{self._table}` WHERE {where}"
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(sql, values)
            return cur.rowcount
