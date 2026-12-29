# 3-Agent Pipeline Implementation Plan

> **For agentic workers:** Use superpowers:subagent-driven-development or superpowers:executing-plans to implement task-by-task.

**Goal:** Create 3-agent pipeline: Planner (LLM decides queries) → Explorer (dumb executor) → ResponseFormatter (LLM writes answer + deterministic charts + styling).

**Architecture (3-Agent Pipeline):**

1. **Planner Agent** (LLM-driven):
   - Input: User question + schema context (pre-loaded, in system prompt)
   - Output: Structured plan `{queries: [...], reasoning: str}`
   - No tools, no exploration—just planning with upfront schema

2. **Explorer Agent** (dumb sequential runner):
   - Input: ExecutionPlan, AsyncSession
   - Output: Raw results `{rows: list[dict], warnings: [...]}`
   - No LLM in loop, no tools—just execute queries via function calls, error recovery

3. **ResponseFormatter Agent** (LLM + deterministic):
   - Input: Raw results + original question
   - Output: Final markdown with narrative + ASCII charts + emojis + colors
   - LLM writes narrative once, deterministic chart generation, no randomness

**Benefits:**
- Simple 3-step flow: plan → execute → format
- LLM used twice (Planner + ResponseFormatter)
- Fast Explorer (no overhead)
- Deterministic charts (no hallucination)
- Schema cached/pre-loaded (not re-queried per request)

---

## Global Constraints

- Python 3.12+, strict typing (mypy enforced)
- Async SQLAlchemy 2.0 with PostgreSQL
- Pydantic v2 schemas only
- LLM calls: Planner only (plan), ResponseFormatter only (narrative)
- Charts: ASCII-rendered, deterministic (no LLM)
- All queries: SELECT-only, read-only
- Max 20 explorer steps, 30s query timeout, 10 queries/execution
- Schema: pre-loaded at startup or cached (not tools)
- No `type: ignore` without rationale

---

## Review Focus

- **Planner hallucinates bad queries**: Schema context wrong or incomplete → test with schema validation
- **Explorer loops forever**: Complex question exhausts steps → test with real step limits and timeout
- **Explorer crashes on query error**: Timeout, permission → test error recovery
- **ResponseFormatter fabricates numbers**: LLM writes ₹5000 but query returned ₹3000 → test against results
- **Charts render incorrectly**: Edge cases (nulls, negative, single point) → test per chart type
- **Final markdown malformed**: Sections missing/reordered after formatting → test structure integrity

---

## File Structure (3-Agent Pipeline)

```
backend/ai/
├── planner/
│   ├── agent.py          # Planner: LLM plans from question + schema context (loads schema in __init__)
│   ├── constants.py      # PLANNER_SYSTEM_PROMPT (includes schema template)
│   ├── schemas.py        # PlannerRequest, ExecutionPlan
│   ├── utils.py          # (optional helper fns)
│   └── __init__.py
├── explorer/
│   ├── agent.py          # Explorer: dumb runner, executes plan sequentially
│   ├── constants.py      # MAX_STEPS, QUERY_TIMEOUT_SECONDS
│   ├── schemas.py        # ExplorerRequest, ExplorerResponse
│   ├── utils.py          # run_query() function (not tool)
│   └── __init__.py
├── response_formatter/
│   ├── agent.py          # ResponseFormatter: LLM writes narrative + charts + styling
│   ├── constants.py      # RESPONSE_SYSTEM_PROMPT, emoji map, colors
│   ├── schemas.py        # ResponseFormatterRequest, FormattedResponse
│   ├── charts.py         # make_chart() + renderers (deterministic)
│   ├── utils.py          # _colorize_terminal(), _colorize_html()
│   └── __init__.py
├── tools/
│   ├── __init__.py
│   ├── database.py       # run_sql(query, session) function
│   └── validators.py     # validate_sql_query()
├── common/, core/        # (unchanged)
└── tests/
    ├── test_planner_agent.py
    ├── test_explorer_agent.py
    ├── test_response_formatter_agent.py
    ├── test_tools_database.py
    └── test_integration.py
```

**Integration:** Planner + Explorer + ResponseFormatter called from existing `/chat` endpoint (not new `/ask` endpoint)


---

## Task 1: Database Tools

**Files:**
- Create: `backend/ai/tools/database.py` (run_sql function)
- Create: `backend/ai/tools/validators.py` (query validation)

**Interfaces:**
- `run_sql(query, session) -> dict`: Execute SELECT, return rows or error

- [ ] **Step 1:** Write test for run_sql

```python
@pytest.mark.asyncio
async def test_run_sql_executes_query(mock_session):
    """run_sql executes SELECT and returns rows."""
    result = await run_sql("SELECT COUNT(*) as cnt FROM transactions", mock_session)
    assert "rows" in result
    assert isinstance(result["rows"], list)
```

- [ ] **Step 2:** Run test, verify it fails

```bash
pytest backend/tests/test_tools_database.py::test_run_sql_executes_query -v
```

- [ ] **Step 3:** Implement `backend/ai/tools/database.py`

```python
async def run_sql(query: str, session: AsyncSession) -> dict:
    """Execute SELECT query, return rows or error."""
    validate_sql_query(query)  # check SELECT-only, no dangerous keywords
    # Execute with timeout=30s, limit to 50 rows
    # Return {"rows": [...], "error": None} or {"rows": [], "error": "..."}
```

- [ ] **Step 4:** Implement validators in `backend/ai/tools/validators.py`

Reject non-SELECT, block CREATE/DROP/DELETE/INSERT/UPDATE/ALTER.

- [ ] **Step 5:** Run tests, verify pass

```bash
pytest backend/tests/test_tools_database.py -v
```

- [ ] **Step 6:** Commit

```bash
git add backend/ai/tools/ backend/tests/test_tools_database.py
git commit -m "feat: add database tools (run_sql, query validators)"
```

---

## Task 2: Planner Agent (Includes Schema Loading)

**Files:**
- Create: `backend/ai/planner/agent.py` (Planner class with schema loading in __init__)
- Create: `backend/ai/planner/constants.py` (PLANNER_SYSTEM_PROMPT with schema template)
- Create: `backend/ai/planner/schemas.py` (ExecutionPlan)

**Interfaces:**
- Input: Question (str)
- Output: `ExecutionPlan` with `{queries: list[str], reasoning: str}`

**Planner responsibilities:**
1. Load schema in `__init__` via information_schema query (once, cached)
2. Format schema into readable prompt snippet
3. Call LLM with question + schema context
4. Parse response into ExecutionPlan

**PLANNER_SYSTEM_PROMPT template:**
```
You are a data analyst planner. You have the database schema:

{SCHEMA_CONTEXT}

Given a user question, plan the SQL queries needed to answer it. Write logical steps (not SQL).
Example:
Q: "Top 5 categories by spending?"
A: {"queries": ["Get transactions grouped by category with sum of amounts", "Order by amount desc, limit 5"], "reasoning": "..."}
```

- [ ] **Step 1:** Write test for plan generation with schema loading

```python
@pytest.mark.asyncio
async def test_planner_loads_schema_and_plans(planner_agent, mock_session):
    """Planner loads schema and generates ExecutionPlan."""
    # Planner initialized with mock_session
    plan = await planner_agent.plan("Top 5 spending categories?")
    assert isinstance(plan, ExecutionPlan)
    assert len(plan.queries) > 0
    assert "category" in str(plan.queries).lower() or "group" in str(plan.queries).lower()
```

- [ ] **Step 2:** Run test, verify it fails

```bash
pytest backend/tests/test_planner_agent.py::test_planner_loads_schema_and_plans -v
```

- [ ] **Step 3:** Create schemas

```python
class ExecutionPlan(BaseModel):
    queries: list[str] = Field(description="Logical query steps (not SQL)")
    reasoning: str = Field(description="Why this plan answers the question")
```

- [ ] **Step 4:** Implement Planner with schema loading in `__init__`

```python
class Planner(BaseAgent):
    def __init__(self, llm_client, session: AsyncSession):
        self._llm_client = llm_client
        self._session = session
        self._schema = None
    
    async def _load_schema(self) -> dict:
        """Query information_schema once, cache as dict."""
        if self._schema is not None:
            return self._schema
        # SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'
        # For each table: SELECT column_name, data_type FROM information_schema.columns
        # Return dict: {"transactions": {"columns": [...], "types": {...}}, ...}
        self._schema = {...}
        return self._schema
    
    def _format_schema_for_prompt(self) -> str:
        """Convert schema dict to readable prompt text."""
        # Build: "transactions: id (uuid), date (date), amount (numeric), ..."
    
    async def plan(self, question: str) -> ExecutionPlan:
        # 1. Load/get cached schema
        schema = await self._load_schema()
        # 2. Format schema into prompt
        schema_text = self._format_schema_for_prompt()
        # 3. Build system prompt with schema
        system_msg = PLANNER_SYSTEM_PROMPT.format(SCHEMA_CONTEXT=schema_text)
        # 4. Call LLM
        response = await self._llm_client.invoke([
            SystemMessage(system_msg),
            HumanMessage(question)
        ])
        # 5. Parse response into ExecutionPlan
        return ExecutionPlan(queries=[...], reasoning="...")
```

- [ ] **Step 5:** Test with realistic questions

"How much did I spend on food?" → Plan includes category filtering.

- [ ] **Step 6:** Run test, verify pass

```bash
pytest backend/tests/test_planner_agent.py::test_planner_loads_schema_and_plans -v
```

- [ ] **Step 7:** Commit

```bash
git add backend/ai/planner/ backend/tests/test_planner_agent.py
git commit -m "feat: implement planner agent with schema loading and planning"
```

---

## Task 3: Explorer Agent

**Files:**
- Create: `backend/ai/explorer/agent.py` (Explorer class)
- Create: `backend/ai/explorer/constants.py` (MAX_STEPS, timeouts)
- Create: `backend/ai/explorer/schemas.py` (ExplorerRequest, ExplorerResponse)
- Create: `backend/ai/explorer/utils.py` (error handling)

**Interfaces:**
- Input: `ExecutionPlan`, `AsyncSession`
- Output: `ExplorerResponse` with `{raw_results: list[dict], warnings: list[str]}`

**Key:** No LLM in loop. Just execute plan sequentially, collect results, log warnings on error.

- [ ] **Step 1:** Write test for explorer execution

```python
@pytest.mark.asyncio
async def test_explorer_executes_plan(explorer_agent, mock_session):
    """Explorer executes plan, collects results."""
    plan = ExecutionPlan(
        queries=["SELECT COUNT(*) as cnt FROM transactions"],
        reasoning="Count"
    )
    result = await explorer_agent.explore(plan)
    assert len(result.raw_results) > 0
    assert isinstance(result.raw_results[0], dict)
```

- [ ] **Step 2:** Run test, verify it fails

```bash
pytest backend/tests/test_explorer_agent.py::test_explorer_executes_plan -v
```

- [ ] **Step 3:** Implement Explorer

```python
class Explorer(BaseAgent):
    async def explore(self, plan: ExecutionPlan, session: AsyncSession) -> ExplorerResponse:
        raw_results = []
        warnings = []
        for step in plan.queries:
            # Convert step to SQL or use as-is
            sql = step_to_sql(step)  # heuristic or just use step
            result = await run_sql(sql, session)
            if result.get("error"):
                warnings.append(f"Query failed: {result['error']}")
                continue
            raw_results.append(result["rows"])
        return ExplorerResponse(raw_results=raw_results, warnings=warnings)
```

- [ ] **Step 4:** Test error recovery

Mock a failing query, verify explorer logs warning and continues.

- [ ] **Step 5:** Run test, verify pass

```bash
pytest backend/tests/test_explorer_agent.py::test_explorer_executes_plan -v
```

- [ ] **Step 6:** Commit

```bash
git add backend/ai/explorer/ backend/tests/test_explorer_agent.py
git commit -m "feat: implement explorer agent (dumb sequential executor with error recovery)"
```

---

## Task 4: ResponseFormatter Agent

**Files:**
- Create: `backend/ai/response_formatter/agent.py` (ResponseFormatter class)
- Create: `backend/ai/response_formatter/constants.py` (RESPONSE_SYSTEM_PROMPT, emojis, colors)
- Create: `backend/ai/response_formatter/schemas.py` (FormattedResponse)
- Create: `backend/ai/response_formatter/charts.py` (make_chart + renderers)
- Create: `backend/ai/response_formatter/utils.py` (colorization)

**Interfaces:**
- Input: Question (str), ExecutionPlan, ExplorerResponse (raw results)
- Output: `FormattedResponse` with final styled markdown

**ResponseFormatter responsibilities:**
1. Call LLM: "Write answer to question using these results" → narrative with ₹ figures
2. Deterministic: Generate ASCII charts from results (from spendly_agent reference)
3. Deterministic: Apply markdown structure (direct answer → data/charts → insights)
4. Deterministic: Colorize for terminal (ANSI) or HTML (style attributes)

**RESPONSE_SYSTEM_PROMPT:**
```
You are an analyst writing a brief report from query results.
Given query results and the original question, write a concise answer in Markdown:

1. DIRECT ANSWER: 1-3 sentences with key ₹ figures
2. DATA: Tables and charts of supporting data
3. INSIGHTS: 2-4 bullets (💡 insight, 📈 trend, ⚠️ caveat)

Rules:
- Only use numbers from the results, never invent
- Format ₹ amounts as ₹X,XXX (thousands separator)
- Keep concise
```

- [ ] **Step 1:** Write test for response generation

```python
@pytest.mark.asyncio
async def test_response_formatter_writes_answer(formatter_agent):
    """ResponseFormatter writes markdown answer from results."""
    plan = ExecutionPlan(queries=["..."], reasoning="...")
    explorer_response = ExplorerResponse(
        raw_results=[[{"category": "Food", "total": 5000}]],
        warnings=[]
    )
    response = await formatter_agent.format("How much on food?", plan, explorer_response)
    assert "₹" in response.answer
    assert "Food" in response.answer
    assert "```text" in response.answer  # has chart
```

- [ ] **Step 2:** Run test, verify it fails

```bash
pytest backend/tests/test_response_formatter_agent.py::test_response_formatter_writes_answer -v
```

- [ ] **Step 3:** Implement ResponseFormatter

```python
class ResponseFormatter(BaseAgent):
    def __init__(self, llm_client):
        self._llm_client = llm_client
    
    async def format(self, question: str, plan: ExecutionPlan, explorer_response: ExplorerResponse) -> FormattedResponse:
        # 1. Call LLM: write narrative from results
        narrative = await self._llm_client.invoke([
            SystemMessage(RESPONSE_SYSTEM_PROMPT),
            HumanMessage(f"Q: {question}\nResults: {json.dumps(explorer_response.raw_results)}")
        ])
        
        # 2. Deterministic: generate charts from results
        charts_md = self._generate_charts(explorer_response.raw_results)
        
        # 3. Combine: answer + charts + styling
        final_md = self._combine_sections(narrative, charts_md)
        
        # 4. Colorize
        styled = self._colorize_for_terminal(final_md)
        
        return FormattedResponse(answer=styled)
```

- [ ] **Step 4:** Implement chart generation (from spendly_agent reference)

Copy _render_bar, _render_line, _render_stacked, _render_histogram, _render_scatter from spendly_agent/agent.py lines 110-227.

- [ ] **Step 5:** Implement colorization

Terminal (ANSI): cyan headings, magenta **Insights**, green ₹ amounts
HTML: style attributes with colors

- [ ] **Step 6:** Run test, verify pass

```bash
pytest backend/tests/test_response_formatter_agent.py::test_response_formatter_writes_answer -v
```

- [ ] **Step 7:** Commit

```bash
git add backend/ai/response_formatter/ backend/tests/test_response_formatter_agent.py
git commit -m "feat: implement response formatter agent (narrative + charts + styling)"
```

---

## Integration with /chat Endpoint

Planner + Explorer + ResponseFormatter called from existing `/chat` endpoint:

```python
# In backend/ai/routers.py or chat handler:

@router.post("/chat")
async def chat(request: ChatRequest, session: AsyncSession = Depends(get_session)):
    # Initialize agents
    planner = Planner(llm_client, session)
    explorer = Explorer()
    formatter = ResponseFormatter(llm_client)
    
    # Run 3-agent pipeline
    plan = await planner.plan(request.question)
    explorer_response = await explorer.explore(plan, session)
    formatted_response = await formatter.format(request.question, plan, explorer_response)
    
    return ChatResponse(answer=formatted_response.answer)
```

No new endpoint needed; integrate into existing `/chat` flow.

---

## Self-Review

✅ **Simple**: 3 agents, 4 tasks (tools → planner → explorer → formatter)  
✅ **LLM efficient**: LLM called twice (Planner + ResponseFormatter)  
✅ **Schema cached**: Loaded once in Planner.__init__, reused  
✅ **Deterministic**: Charts, colors, formatting have no randomness  
✅ **Error handling**: Explorer recovers, pipeline doesn't crash  
✅ **Review Focus**: All 6 risk items testable per layer  
✅ **Fast**: No exploration overhead, direct execution  
✅ **No new endpoint**: Integrates into existing `/chat` endpoint

---

## Tasks Summary

1. **Database Tools** (run_sql, validators) — 1 commit
2. **Planner Agent** (schema loading + planning) — 1 commit
3. **Explorer Agent** (sequential execution) — 1 commit
4. **ResponseFormatter Agent** (narrative + charts + styling) — 1 commit

Total: 4 tasks, 4 commits
