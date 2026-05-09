from __future__ import annotations

from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from .AbstractBaseResource import AbstractBaseResource
from ..services.MySQLDataService import MySQLDataService


CUSTOMER_COLUMNS = [
    "customerNumber",
    "customerName",
    "contactLastName",
    "contactFirstName",
    "phone",
    "addressLine1",
    "addressLine2",
    "city",
    "state",
    "postalCode",
    "country",
    "salesRepEmployeeNumber",
    "creditLimit",
]


class Customer(BaseModel):
    customerNumber: Optional[int] = None
    customerName: Optional[str] = None
    contactLastName: Optional[str] = None
    contactFirstName: Optional[str] = None
    phone: Optional[str] = None
    addressLine1: Optional[str] = None
    addressLine2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postalCode: Optional[str] = None
    country: Optional[str] = None
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[Decimal] = None


class CustomerCollection(BaseModel):
    items: list[Customer] = Field(default_factory=list)


class CustomerResource(AbstractBaseResource):
    def __init__(self, config: dict | None = None) -> None:
        cfg = dict(config or {})
        super().__init__(cfg)
        self._service = MySQLDataService({
            "table_name": "customers",
            "primary_key_field": "customerNumber",
            "allowed_columns": CUSTOMER_COLUMNS,
            **cfg,
        })

    def get(self, template: dict) -> CustomerCollection:
        rows = self._service.retrieveByTemplate(template or {})
        return CustomerCollection(items=[Customer.model_validate(r) for r in rows])

    def get_by_id(self, id) -> Customer:  # noqa: A002
        row = self._service.retrieveByPrimaryKey(int(id))
        if not row:
            raise ValueError(f"No customer with customerNumber {id!r}")
        return Customer.model_validate(row)

    def post(self, new_data: Customer) -> str:
        data = new_data.model_dump(exclude_none=True)
        return self._service.create(data)

    def put(self, customer_number, new_data: Customer) -> int:
        data = new_data.model_dump(exclude_none=True)
        data.pop("customerNumber", None)
        return self._service.updateByPrimaryKey(int(customer_number), data)

    def delete(self, id) -> int:  # noqa: A002
        return self._service.deleteByPrimaryKey(int(id))
