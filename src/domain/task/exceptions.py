from src.domain.common.exceptions.base import DomainException


class ScopeViolation(DomainException):
    pass


class TaskNotFound(DomainException):
    pass
