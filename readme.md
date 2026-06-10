# 🏭 Supply Chain Query Agent

A LangChain-powered multi-agent supply chain query system using Groq as the LLM backend.

## Tech Stack
- Python 3.11, LangChain, langchain-groq, Streamlit, Docker

## Setup

1. Clone the repo and create a virtual environment:
```bash
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
```

2. Create a `.env` file:
GROQ_API_KEY=your_key_here

3. Run:
```bash
   streamlit run app.py
```

## Docker

```bash
docker build -t supply-chain-agent .
docker run -p 8501:8501 --env-file .env supply-chain-agent
```

## Sample Questions
- "What is the status of order ORD-1001?"
- "Track the delivery for ORD-1005"
- "Which parts are low on stock?"
- "Tell me about supplier SUP-002"
- "Show me all inventory levels"
