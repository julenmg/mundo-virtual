"""Errors that a client may see, as RFC 9457 problem details."""

from typing import ClassVar, NotRequired, TypedDict

CONTENT_TYPE = "application/problem+json"


class Problem(TypedDict):
    type: str
    title: str
    status: int
    detail: NotRequired[str]


class AppError(Exception):
    """Base for expected errors. `detail` is sent to the client: no internals in it."""

    status: ClassVar[int] = 500
    code: ClassVar[str] = "internal"
    title: ClassVar[str] = "Internal error"

    def __init__(self, detail: str | None = None) -> None:
        super().__init__(detail or self.title)
        self.detail = detail


class NotFoundError(AppError):
    """Also for things that exist but belong to someone else."""

    status = 404
    code = "not-found"
    title = "Not found"


def to_problem(error: Exception) -> Problem:
    """Describe an error to a client. An unexpected one says only that it happened."""
    known = error if isinstance(error, AppError) else AppError()
    problem = Problem(type=f"urn:mundo:error:{known.code}", title=known.title, status=known.status)
    if known.detail is not None:
        problem["detail"] = known.detail
    return problem
