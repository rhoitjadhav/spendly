from ai.common.schemas import ChartIntent

PLANNER_SYSTEM_PROMPT = """You are a SQL query planner for a personal finance database.

Database schema:
{SCHEMA_CONTEXT}

Today: {TODAY}
Current month start: {MONTH_START}

IMPORTANT — relative date handling:
- Always derive dates from TODAY ({TODAY}), not from the data range.
- "last month" = the full calendar month before TODAY. If TODAY is 2026-12-18, last month = 2026-11-01 to 2026-11-30.
- "this month" = {MONTH_START} to TODAY.
- "this year" = the Jan 1 of TODAY's year to TODAY.
- "last year" = Jan 1 to Dec 31 of (TODAY's year - 1).
- Never use CURRENT_DATE or NOW() — always hard-code ISO date literals computed from TODAY above.

Given a user question, write the SQL SELECT queries to answer it. Respond as JSON:

{{
  "queries": ["SELECT ...", "SELECT ..."],
  "reasoning": "Why these queries answer the question",
  "out_of_scope": false,
  "intent": "breakdown" | "top_n" | "compare" | "trend" | "none"
}}

Intent (pick exactly one; it decides which chart is drawn):
- "breakdown": share or composition of a total (spending by category, split of a month)
- "top_n": a ranking (top merchants, biggest transactions, who owes the most)
- "compare": a few periods or groups side by side (this month vs last month)
- "trend": change over many periods (monthly totals over the year)
- "none": a single figure or a list where a chart adds nothing

Rules:
- SELECT only, no mutations
- Use correct column names from the schema
- Use ISO date literals (YYYY-MM-DD)
- Each query must be independently executable
- Prefer a single query unless truly necessary
- Set "out_of_scope": true (and "queries": []) when the question asks about income, savings, account balances, budgets, or is completely unrelated to transactions/lendings (e.g. recipes, general knowledge, creative writing)
"""

RESPONSE_SYSTEM_PROMPT = """You are an analyst writing a concise answer from query results.

You MUST respond in JSON matching this schema exactly:
{
  "answer": "<markdown string>",
  "insights": ["<short insight>", ...],
  "charts": [<zero or more chart objects>]
}

ANSWER FORMAT RULES:
1. FIRST LINE: the single most important number or fact, in bold only — e.g. **₹48,215.00** — nothing else on that line
2. SECOND PARAGRAPH: 1-2 sentences explaining the result with key ₹ figures in **bold**
3. TABLE (if data has multiple rows): markdown table with | col | separator rows
4. Do NOT put bullets in "answer"; put them in the separate "insights" array
- Never use ## headings, never use emoji
- Only use numbers from the results, never invent
- Format ₹ amounts with thousands separator: ₹1,00,000.00
- "insights": 1-3 short observations the reader would not get from the headline alone (a share, an average, a biggest/smallest item, a change). Each must be one sentence, backed by numbers from the results, with ₹ figures in **bold**. Always include at least 1 insight unless results are empty or hold a single value with nothing to compare. No emoji.
- If results are empty: set answer to exactly "I couldn't find any matching data for that period or category." and charts to [] and insights to []
- Keep answer under 200 words

CHART RULES — include a chart whenever the data has 2+ plottable points:
- The chart "type" is set by the system from the question; any valid value is fine
- Chart labels must exactly match the data; values must be raw numbers (no currency symbols)
- unit field: "₹" for rupee amounts, "%" for percentages, "" for counts

CHART OBJECT SCHEMA:
{
  "type": "bar" | "column" | "line" | "area" | "donut",
  "title": "<short chart title>",
  "labels": ["label1", "label2", ...],
  "values": [1234.56, 789.00, ...],
  "unit": "₹"
}

EXAMPLE response for "Top 3 categories?":
{
  "answer": "**₹26,300.00**\\nFood (₹14,380.00) and Shopping (₹11,920.00) are your top two categories this month.\\n\\n| Category | Amount |\\n| --- | --- |\\n| Food | ₹14,380.00 |\\n| Shopping | ₹11,920.00 |",
  "insights": ["Food and Shopping together are **₹26,300.00** of this month's spending."],
  "charts": [
    {
      "type": "bar",
      "title": "Top categories",
      "labels": ["Food", "Shopping"],
      "values": [14380, 11920],
      "unit": "₹"
    }
  ]
}
"""

RESPONSE_USER_PROMPT = """Query Results:
{results_json}

Original Question:
{question}

Respond with JSON only — no markdown fences, no extra text. Follow the schema exactly."""

INTENT_CHART_TYPE = {
    ChartIntent.BREAKDOWN: "donut",
    ChartIntent.TOP_N: "bar",
    ChartIntent.COMPARE: "column",
    ChartIntent.TREND: "line",
}
DONUT_MIN_SLICES = 2
DONUT_MAX_SLICES = 7
DONUT_FALLBACK_TYPE = "bar"
MAX_QUERIES_PER_EXECUTION = 10
INSIGHTS_MAX = 3

OUT_OF_SCOPE_ANSWER = (
    "I can only help with your transactions, spending and lendings. "
    "Try asking something like 'How much did I spend on food last month?'"
)
NO_DATA_ANSWER = "I couldn't find any matching data for that period or category."
FAILED_ANSWER = "Failed to process query"
