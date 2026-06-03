import time
from dataclasses import dataclass
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.application.task.dto.task_dto import ContextEntryDTO
from src.infrastructure.persistence.db.models.context_entry_model import ContextEntryModel


@dataclass
class SqlAlchemyContextRepo:
    session: AsyncSession

    async def save(self, task_id: int, type_: str, message: str, agent: str) -> None:
        model = ContextEntryModel(
            task_id=task_id,
            type=type_,
            message=message[:4096],
            agent=agent,
            timestamp=int(time.time()),
        )
        self.session.add(model)
        await self.session.commit()

    async def get_by_task(self, task_id: int) -> list[ContextEntryDTO]:
        result = await self.session.execute(
            select(ContextEntryModel)
            .where(ContextEntryModel.task_id == task_id)
            .order_by(ContextEntryModel.timestamp)
        )
        models = result.scalars().all()
        return [
            ContextEntryDTO(
                id=m.id,
                task_id=m.task_id,
                type=m.type,
                message=m.message,
                agent=m.agent,
                timestamp=m.timestamp,
            )
            for m in models
        ]
