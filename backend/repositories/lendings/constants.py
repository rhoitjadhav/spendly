"""Constants for the lendings repository."""

from enum import StrEnum


class LendingStatus(StrEnum):
    OUTSTANDING = "outstanding"
    SETTLED = "settled"
    PARTIAL = "partial"
