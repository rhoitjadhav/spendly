"""Exceptions shared across modules — mapped to HTTP statuses in main.py."""


class AppError(Exception):
    """Base class for domain errors raised by services."""

    status_code = 500
    code = "APP_ERROR"


class NotFoundError(AppError):
    status_code = 404


class TransactionNotFoundError(NotFoundError):
    code = "TRANSACTION_NOT_FOUND"

    def __init__(self) -> None:
        super().__init__("Transaction not found")


class LendingNotFoundError(NotFoundError):
    code = "LENDING_NOT_FOUND"

    def __init__(self) -> None:
        super().__init__("Lending not found")


class JobNotFoundError(NotFoundError):
    code = "JOB_NOT_FOUND"

    def __init__(self) -> None:
        super().__init__("Job not found")


class InvalidSourceError(AppError):
    status_code = 400
    code = "INVALID_SOURCE"

    def __init__(self, valid_sources: set[str]) -> None:
        super().__init__(f"Invalid source. Must be one of {valid_sources}")


class InvalidFileTypeError(AppError):
    status_code = 400
    code = "INVALID_FILE_TYPE"

    def __init__(self) -> None:
        super().__init__("Only PDF files are accepted")
