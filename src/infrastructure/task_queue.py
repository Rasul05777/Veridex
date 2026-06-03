import asyncio
from dataclasses import dataclass, field


@dataclass
class AsyncTaskQueue:
    _queue: asyncio.Queue = field(default_factory=asyncio.Queue, init=False)

    async def enqueue(self, task_id: int) -> None:
        self._queue.put_nowait(task_id)

    async def dequeue(self) -> int:
        return await self._queue.get()

    def task_done(self) -> None:
        self._queue.task_done()
