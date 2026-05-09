from __future__ import annotations

from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from .AbstractBaseResource import AbstractBaseResource
from ..services.MySQLDataService import MySQLDataService


ORDERDETAIL_COLUMNS = [
    "orderNumber",
    "productCode",
    "quantityOrdered",
    "priceEach",
    "orderLineNumber",
]


class OrderDetail(BaseModel):
    orderNumber: Optional[int] = None
    productCode: Optional[str] = None
    quantityOrdered: Optional[int] = None
    priceEach: Optional[Decimal] = None
    orderLineNumber: Optional[int] = None


class OrderDetailCollection(BaseModel):
    items: list[OrderDetail] = Field(default_factory=list)


class OrderDetailsResource(AbstractBaseResource):
    def __init__(self, config: dict | None = None) -> None:
        cfg = dict(config or {})
        super().__init__(cfg)
        self._service = MySQLDataService({
            "table_name": "orderdetails",
            "primary_key_field": ["orderNumber", "productCode"],
            "allowed_columns": ORDERDETAIL_COLUMNS,
            **cfg,
        })

    @staticmethod
    def _make_key(order_number, product_code) -> dict:
        return {"orderNumber": int(order_number), "productCode": str(product_code)}

    def get(self, template: dict) -> OrderDetailCollection:
        rows = self._service.retrieveByTemplate(template or {})
        return OrderDetailCollection(items=[OrderDetail.model_validate(r) for r in rows])

    def get_by_id(self, id) -> OrderDetail:  # noqa: A002
        # `id` must be a dict {orderNumber, productCode}
        row = self._service.retrieveByPrimaryKey(id)
        if not row:
            raise ValueError(f"No orderdetail for {id!r}")
        return OrderDetail.model_validate(row)

    def get_by_composite(self, order_number, product_code) -> OrderDetail:
        return self.get_by_id(self._make_key(order_number, product_code))

    def post(self, new_data: OrderDetail) -> str:
        data = new_data.model_dump(exclude_none=True, mode="json")
        return self._service.create(data)

    def put(self, character_id, new_data: OrderDetail) -> int:
        # `character_id` here is a composite-key dict
        data = new_data.model_dump(exclude_none=True, mode="json")
        for k in ("orderNumber", "productCode"):
            data.pop(k, None)
        return self._service.updateByPrimaryKey(character_id, data)

    def put_by_composite(self, order_number, product_code, new_data: OrderDetail) -> int:
        return self.put(self._make_key(order_number, product_code), new_data)

    def delete(self, id) -> int:  # noqa: A002
        return self._service.deleteByPrimaryKey(id)

    def delete_by_composite(self, order_number, product_code) -> int:
        return self.delete(self._make_key(order_number, product_code))
