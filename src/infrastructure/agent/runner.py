import json
from dataclasses import dataclass
from src.application.task.interfaces.persistence.task_repo import TaskRepo
from src.application.task.interfaces.persistence.task_context_repo import TaskContextRepo
from src.domain.task.value_objects.task_status import TaskStatus, RUNNING, DONE, ERROR
from src.infrastructure.agent.build import build_graph
from src.infrastructure.log.config import get_logger
from src.settings.config import settings

log = get_logger()


@dataclass
class AgentRunner:
    task_repo: TaskRepo
    context_repo: TaskContextRepo

    async def run(self, task_id: int) -> None:
        task = await self.task_repo.get_by_id(task_id)
        if task is None:
            return

        task.mark_running()
        await self.task_repo.update_status(task_id, task.status)

        graph = build_graph()
        state = {
            "task_id": task_id,
            "goal": task.goal,
            "target": task.target.value,
            "plan": [],
            "messages": [],
            "findings": [],
            "verified": False,
            "iterations": 0,
            "max_iterations": settings.max_iterations,
        }

        try:
            async for event in graph.astream(state):
                for node_name, output in event.items():
                    for msg in output.get("messages", []):
                        for entry in self._entries_from_message(msg):
                            await self.context_repo.save(
                                task_id=task_id,
                                type_=entry["type"],
                                message=entry["message"],
                                agent=node_name,
                            )
                    for finding in output.get("findings", []):
                        await self.context_repo.save(
                            task_id=task_id,
                            type_="finding",
                            message=json.dumps(finding, ensure_ascii=False)[:4096],
                            agent=node_name,
                        )
            task.mark_done()
            await self.task_repo.update_status(task_id, task.status)
            log.info("task done", task_id=task_id)
        except Exception as exc:
            log.error("agent error", task_id=task_id, error=str(exc))
            task.mark_error()
            await self.task_repo.update_status(task_id, task.status)

    def _entries_from_message(self, msg: dict) -> list[dict]:
        role = msg.get("role", "unknown")
        if role == "tool":
            return [{"type": "observation", "message": str(msg.get("content", ""))}]
        entries = []
        content = msg.get("content")
        if content:
            entries.append({"type": "thought", "message": str(content)})
        for tc in msg.get("tool_calls") or []:
            fn = tc.get("function", {})
            try:
                args = json.loads(fn.get("arguments", "{}"))
            except (TypeError, json.JSONDecodeError):
                args = {"raw": fn.get("arguments", "")}
            entries.append({
                "type": "action",
                "message": json.dumps({"tool_call_id": tc.get("id"), "tool": fn.get("name"), "arguments": args}, ensure_ascii=False),
            })
        if not entries:
            entries.append({"type": "thought", "message": ""})
        return entries
