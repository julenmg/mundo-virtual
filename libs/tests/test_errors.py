from common.errors import AppError, NotFoundError, to_problem


def test_known_errors_become_problem_details() -> None:
    assert to_problem(NotFoundError("No such account")) == {
        "type": "urn:mundo:error:not-found",
        "title": "Not found",
        "status": 404,
        "detail": "No such account",
    }


def test_detail_is_optional() -> None:
    assert "detail" not in to_problem(NotFoundError())


def test_services_can_define_their_own_errors() -> None:
    class InsufficientFundsError(AppError):
        status = 422
        code = "insufficient-funds"
        title = "Insufficient funds"

    problem = to_problem(InsufficientFundsError())

    assert problem["status"] == 422
    assert problem["type"] == "urn:mundo:error:insufficient-funds"


def test_unexpected_errors_reveal_nothing() -> None:
    problem = to_problem(RuntimeError("password=hunter2 at db-1"))

    assert problem == {
        "type": "urn:mundo:error:internal",
        "title": "Internal error",
        "status": 500,
    }
