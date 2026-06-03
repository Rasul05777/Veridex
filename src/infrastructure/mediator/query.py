from abc import ABC, abstractmethod
from typing import Any
from src.application.common.query import Query


class QueryMediator(ABC):
    @abstractmethod
    async def handle_query(self, query: Query) -> Any: ...
