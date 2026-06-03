from typing import Type


class CommandHandlersNotRegisteredException(Exception):
    def __init__(self, command_type: Type) -> None:
        super().__init__(f"No handlers registered for command: {command_type.__name__}")


class QueryHandlerNotRegisteredException(Exception):
    def __init__(self, query_type: Type) -> None:
        super().__init__(f"No handler registered for query: {query_type.__name__}")
