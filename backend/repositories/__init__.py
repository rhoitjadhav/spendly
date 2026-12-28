"""Importing the model modules here registers every table with the declarative registry."""

from repositories.lendings import models as _lendings_models  # noqa: F401
from repositories.transactions import models as _transactions_models  # noqa: F401
from repositories.upload_jobs import models as _upload_jobs_models  # noqa: F401
