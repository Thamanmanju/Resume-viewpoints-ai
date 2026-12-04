# Resume Insights AI

A portfolio-ready resume analysis application built with Python, Streamlit, and the OpenAI API.

## Features

- Extracts resume text from PDF, DOCX, and TXT files.
- Uses an LLM to identify candidate details, skills, experience, education, certifications, and projects.
- Generates strengths and improvement suggestions.
- Optionally compares a resume with a pasted job description.
- Returns a downloadable JSON report.
- Processes uploaded files in memory; this starter app does not save them to disk.

> The job-match percentage is an AI-generated estimate. It is not an official ATS score, guarantee of interview selection, or hiring decision.

## Tech stack

- Python 3.10+
- Streamlit
- OpenAI Python SDK (Responses API)
- pypdf and python-docx
- python-dotenv
- uv for dependency management

## Setup on Windows (PowerShell)

### 1. Open the project folder

```powershell
cd path\to\Resume-Insights-AI
```

### 2. Create and sync the environment

Install uv if it is not installed, then run:

```powershell
uv sync
```

### 3. Configure your API key

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder with your own API key:

```text
OPENAI_API_KEY=your_real_api_key
OPENAI_MODEL=gpt-4.1-mini
```

Never paste your API key into Python code or commit `.env` to GitHub. The OpenAI API is billed separately from ChatGPT subscriptions; check your API billing and usage before making requests.

### 4. Start the application

```powershell
uv run streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

## Project structure

```text
Resume-Insights-AI/
├── app.py
├── src/
│   └── resume_insights/
│       ├── __init__.py
│       ├── analyzer.py
│       └── document_parser.py
├── tests/
│   └── test_document_parser.py
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Privacy and limitations

- Resume documents contain personal information. Use resumes only with permission.
- The uploaded file is read in memory by this application and its text is sent to the configured OpenAI API for analysis.
- Avoid uploading sensitive information that is not needed for the analysis.
- Scanned/image-only PDFs may not contain extractable text; OCR support is a future enhancement.
- Always verify extracted details and AI suggestions before using them in an application.

## Roadmap

- OCR for scanned resumes
- Resume history and comparison
- More robust evaluation tests
- Export to PDF
- Authentication and deployment hardening
