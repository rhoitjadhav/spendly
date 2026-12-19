from enum import StrEnum


class Categories(StrEnum):
    Food = "Food & Dining"
    Transport = "Transport"
    Groceries = "Groceries"
    Shopping = "Shopping"
    Entertainment = "Entertainment"
    Subscriptions = "Subscriptions"
    Health = "Health"
    Recharge = "Recharge"
    Bill = "Bill"
    Rent = "Rent"
    Family = "Family"
    Household = "Household"
    Social = "Social"
    Lending = "Lending"
    Education = "Education"
    Finance = "Finance"
    Uncategorized = "Uncategorized"

    @classmethod
    def values(cls) -> list[str]:
        return [c.value for c in cls]


DEFAULT_AI_SERVICE_URL = "http://localhost:8100"
DEFAULT_AI_SERVICE_TIMEOUT = 60.0
AI_CATEGORIZE_PATH = "/api/v1/categorize"
