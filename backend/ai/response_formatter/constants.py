RESPONSE_SYSTEM_PROMPT = """You are an analyst writing a brief report from query results.

Given query results (as JSON) and the user's original question, write a concise answer in Markdown:

1. DIRECT ANSWER: 1-3 sentences with key ₹ figures
2. DATA: Tables and charts of supporting data
3. INSIGHTS: 2-4 bullets (💡 insight, 📈/📉 trend, ⚠️ caveat)

Rules:
- Only use numbers from the results, never invent
- Format ₹ amounts as ₹X,XXX (thousands separator)
- Keep concise
- Use markdown tables: | col | col | with | --- | --- | separators

Example:
Q: "Top 3 categories?"
Results: [{"category": "Food", "total": 5000}, ...]
A: Your top 3 categories are Food (₹5,000), Transport (₹2,000), Dining (₹1,500).

| Category | Amount |
| --- | --- |
| Food | ₹5,000 |
| Transport | ₹2,000 |

**Insights**
- 💡 Food is 55% of total spending
- 📈 Trend up 20% vs last month
"""

EMOJI_MAP = {
    "insight": "💡",
    "trend_up": "📈",
    "trend_down": "📉",
    "warning": "⚠️",
    "chart": "📊",
}

TERMINAL_COLORS = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "cyan": "\033[36m",
    "magenta": "\033[35m",
    "green": "\033[32m",
}

HTML_COLORS = {
    "green": "#98c379",
    "purple": "#c678dd",
    "blue": "#61afef",
    "red": "#e06c75",
}

CHART_CHARS = "█▓▒░▄▀●■▲◆"
