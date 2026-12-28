"""Constants for the documents module."""

VALID_SOURCES = {"navi", "phonepe", "googlepay"}

CSV_FIELDNAMES = [
    "Date", "Description", "Merchant", "Amount", "Category", "Account", "Note", "Source",
]
CSV_FILENAME = "transactions.csv"
