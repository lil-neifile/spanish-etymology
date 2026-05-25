# Spanish Etymology Coach

A learning app for Spanish vocabulary that combines:
- Word meaning and translation APIs
- False-friend detection from a curated dataset
- Etymology enrichment
- A LangGraph pipeline for multi-step reasoning
- Groq as the LLM provider
- Streamlit as the UI

## What It Does

Given a Spanish word, the app builds a study card with:
- Definitions
- Translations
- Spanish etymology
- False-friend warning (when found)
- Common origin and divergence notes
- A mnemonic to help retention

## API Keys Setup

This project uses environment variables for external APIs.

Required variables:
- `GROQ_API_KEY`: used by Groq LLM calls
- `DICTIONARY_API_KEY`: used by the dictionary translation endpoint

### 1. Create a local env file

Copy the sample file and fill in real values:

```bash
cp .env.example .env
```

Then edit `.env`:

```env
GROQ_API_KEY=your_groq_key_here
DICTIONARY_API_KEY=your_dictionary_key_here
```

### 2. Keep keys private

- Do not commit `.env`
- Rotate keys if they are leaked
- Use separate keys for dev/prod when possible

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m ensurepip --upgrade
python -m pip install -U pip
pip install -r requirements.txt
```

## Run Streamlit App

```bash
source .venv/bin/activate
python src/main.py
```

Or run Streamlit explicitly:

```bash
source .venv/bin/activate
streamlit run src/main.py
```

## Run CLI Mode (No Browser)

If you want terminal mode instead of Streamlit UI:

```bash
source .venv/bin/activate
python src/main.py --cli
```

## Run Quick Pipeline Smoke Check

```bash
source .venv/bin/activate
python -c "from src.service import run_pipeline_sync; from src.groq_connector import GroqLLM; r=run_pipeline_sync('actual', GroqLLM()); print(r.word, r.is_false_friend, r.false_friend)"
```

## Project Structure

- `src/schemas.py`: Pydantic models for state/results
- `src/groq_connector.py`: Groq structured output connector
- `src/linguistics.py`: external API and CSV data fetchers
- `src/nodes.py`: LangGraph node implementations
- `src/service.py`: graph wiring and pipeline runner
- `src/main.py`: Streamlit UI

## Next Steps (Phase 2)

1. Add deterministic tests with mocked APIs and mocked LLM responses.
2. Add retry/backoff and provider fallback ranking for etymology sources.
3. Add Streamlit learning history and review mode for repeated practice.
4. Add logging and observability for each node execution.
5. Add deployment docs (local Docker and cloud target).