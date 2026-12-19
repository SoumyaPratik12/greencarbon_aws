import os
from datetime import datetime, timezone
from decimal import Decimal
from threading import RLock
from uuid import uuid4
import boto3

class WorkloadRepository:
    """DynamoDB in configured deployments; process-local storage for local demo."""
    def __init__(self, table=None, use_memory: bool = False):
        self._table = table
        self._use_memory = use_memory
        self._memory: dict[str, dict] = {}
        self._lock = RLock()

    @property
    def table(self):
        if self._table is None and not self._use_memory and os.getenv("DYNAMODB_TABLE_NAME"):
            self._table = boto3.resource(
                "dynamodb", region_name=os.getenv("AWS_REGION", "ap-south-1")
            ).Table(os.environ["DYNAMODB_TABLE_NAME"])
        return self._table

    @staticmethod
    def _json_safe(value):
        if isinstance(value, Decimal):
            return float(value)
        if isinstance(value, dict):
            return {k: WorkloadRepository._json_safe(v) for k, v in value.items()}
        if isinstance(value, list):
            return [WorkloadRepository._json_safe(v) for v in value]
        return value

    @staticmethod
    def _ddb_safe(value):
        if isinstance(value, float):
            return Decimal(str(value))
        if isinstance(value, dict):
            return {k: WorkloadRepository._ddb_safe(v) for k, v in value.items()}
        if isinstance(value, list):
            return [WorkloadRepository._ddb_safe(v) for v in value]
        return value

    def create(self, payload: dict) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        item = {**payload, "workload_id": str(uuid4()), "status": "submitted",
                "created_at": now, "updated_at": now}
        if self.table is not None:
            self.table.put_item(Item=self._ddb_safe(item),
                                ConditionExpression="attribute_not_exists(workload_id)")
        else:
            with self._lock:
                self._memory[item["workload_id"]] = item
        return item

    def get(self, workload_id: str):
        if self.table is not None:
            response = self.table.get_item(Key={"workload_id": workload_id})
            item = response.get("Item")
            return self._json_safe(item) if item else None
        with self._lock:
            return self._memory.get(workload_id)

    def list(self, limit: int = 100) -> list[dict]:
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        if self.table is not None:
            response = self.table.scan(Limit=limit)
            return [self._json_safe(x) for x in response.get("Items", [])]
        with self._lock:
            return list(self._memory.values())[:limit]

    def delete(self, workload_id: str) -> bool:
        if self.table is not None:
            response = self.table.delete_item(
                Key={"workload_id": workload_id}, ReturnValues="ALL_OLD"
            )
            return bool(response.get("Attributes"))
        with self._lock:
            return self._memory.pop(workload_id, None) is not None

workload_repository = WorkloadRepository()
