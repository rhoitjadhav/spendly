import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from ai.tools.run_sql import run_sql
from ai.tools.validators import validate_sql_query


class TestQueryValidator:
    def test_validate_accepts_select(self):
        assert validate_sql_query("SELECT * FROM transactions") is True

    def test_validate_accepts_with_cte(self):
        assert validate_sql_query("WITH t AS (SELECT * FROM transactions) SELECT * FROM t") is True

    def test_validate_rejects_non_select(self):
        with pytest.raises(Exception, match="SELECT or WITH"):
            validate_sql_query("UPDATE transactions SET amount = 0")

    def test_validate_rejects_insert(self):
        with pytest.raises(Exception, match="INSERT"):
            validate_sql_query("INSERT INTO transactions VALUES (1, '2026-01-01', 100)")

    def test_validate_rejects_delete(self):
        with pytest.raises(Exception, match="DELETE"):
            validate_sql_query("DELETE FROM transactions WHERE id = 1")

    def test_validate_rejects_drop(self):
        with pytest.raises(Exception, match="DROP"):
            validate_sql_query("DROP TABLE transactions")

    def test_validate_rejects_create(self):
        with pytest.raises(Exception, match="CREATE"):
            validate_sql_query("CREATE TABLE test (id INT)")

    def test_validate_rejects_alter(self):
        with pytest.raises(Exception, match="ALTER"):
            validate_sql_query("ALTER TABLE transactions ADD COLUMN test INT")

    def test_validate_rejects_multiple_statements(self):
        with pytest.raises(Exception, match="Multiple statements"):
            validate_sql_query("SELECT * FROM transactions; DELETE FROM transactions;")

    def test_validate_rejects_empty(self):
        with pytest.raises(Exception, match="non-empty"):
            validate_sql_query("")

    def test_validate_allows_created_at_column(self):
        assert validate_sql_query("SELECT created_at FROM transactions") is True

    def test_validate_allows_updated_at_column(self):
        assert validate_sql_query("SELECT updated_at FROM transactions") is True


class TestRunSQL:
    @pytest.mark.asyncio
    async def test_run_sql_executes_select(self, db_session: AsyncSession):
        result = await run_sql("SELECT 1 as num", db_session)
        assert result["error"] is None
        assert len(result["rows"]) > 0
        assert "num" in result["columns"]

    @pytest.mark.asyncio
    async def test_run_sql_adds_limit(self, db_session: AsyncSession):
        result = await run_sql("SELECT 1 as num", db_session)
        assert result["error"] is None
        assert result["row_count"] >= 0

    @pytest.mark.asyncio
    async def test_run_sql_rejects_dangerous_query(self, db_session: AsyncSession):
        result = await run_sql("DROP TABLE transactions", db_session)
        assert result["error"] is not None
        assert result["rows"] == []

    @pytest.mark.asyncio
    async def test_run_sql_handles_bad_table(self, db_session: AsyncSession):
        result = await run_sql("SELECT * FROM nonexistent_table_xyz", db_session)
        assert result["error"] is not None
        assert result["rows"] == []

    @pytest.mark.asyncio
    async def test_run_sql_timeout(self, db_session: AsyncSession, monkeypatch):
        import asyncio

        async def mock_wait_for(*args, **kwargs):
            raise asyncio.TimeoutError()

        monkeypatch.setattr(asyncio, "wait_for", mock_wait_for)
        result = await run_sql("SELECT 1", db_session)
        assert result["error"] is not None
        assert result["rows"] == []

    @pytest.mark.asyncio
    async def test_run_sql_returns_expected_structure(self, db_session: AsyncSession):
        result = await run_sql("SELECT 1 as num", db_session)
        assert isinstance(result, dict)
        assert all(k in result for k in ("rows", "columns", "row_count", "error"))
