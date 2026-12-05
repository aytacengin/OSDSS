"""Small, immutable definitions shared by independent service modules."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Operation:
    id: str
    description: str
    changes_device: bool = False


@dataclass(frozen=True)
class Module:
    id: str
    title: str
    operations: tuple[Operation, ...]

    def operation(self, operation_id: str) -> Operation:
        for operation in self.operations:
            if operation.id == operation_id:
                return operation
        raise KeyError(f"Unknown operation: {self.id}.{operation_id}")
