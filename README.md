# Task18 — Local Resume Analyzer

A small, local FastAPI service that extracts resume skills, compares them with required skills in a job description, and returns a transparent keyword-match score. It is a prototype for demonstration and review, not a hiring decision system.

## Purpose

Submit a resume as UTF-8 TXT, text-based PDF, or pasted text together with a job description. The API returns structured fields for the candidate name, skills, matched and missing requirements, score, and a short explanation. By default, it uses explicit `Skills:` lines and does not call an external service.

## Architecture

1. **FastAPI** accepts JSON, form data, or one uploaded file at `POST /analyze`.
2. **Input validation** limits request and text sizes and checks TXT/PDF format. PDFs are parsed locally with `pypdf`.
3. **Extraction provider** is selected at startup:
   - **Rules mode** (default): reads explicit `Skills:` or `Required skills:` lines; does not infer a candidate name.
   - **Local model mode**: selected when `MODEL_DIR/model.gguf` exists. The app invokes `MODEL_DIR/llama/llama-cli.exe` and validates its JSON output.
4. **Scoring** checks whether each required skill appears in the resume, case-insensitively. Each required skill has equal weight.
5. **Response** is a validated JSON object. `GET /health` reports the active provider; FastAPI's interactive API page is at `/docs`.

All application processing is local. The model executable and model file, if used, must be supplied separately.

## Setup

Requires Python 3.10 or later. From the project directory, create and activate a virtual environment, then install the dependencies:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install fastapi uvicorn python-dotenv pydantic pypdf python-multipart
```

For the optional Windows screen recorder, install its additional dependency into the same environment:

```powershell
python -m pip install imageio-ffmpeg
```

Then run `python Task18_Bonus.py --check` to verify recorder availability, or `python Task18_Bonus.py` to record the four-scene demo. Recording requires an interactive Windows desktop with GDI capture support and creates a timestamped MP4 and log. It uses the built-in fictional sample if `sample.txt` is absent.

Copy the optional configuration template:

```powershell
Copy-Item .env.example .env
```

The default `MODEL_DIR=models` uses the project's `models` directory. If `models/model.gguf` is absent, the service stays in rules mode. To use a local model, place a compatible `model.gguf` there and the llama.cpp Windows executable at `models/llama/llama-cli.exe`, or set `MODEL_DIR` in `.env` to their parent directory. Relative paths are resolved from the process's current working directory; run the commands below from the project directory.

## Run

Run the automated sample and empty-upload check:

```powershell
python Task18.py
```

Run the same demo with pauses for a presentation:

```powershell
python Task18.py --present
```

Start the API on loopback at `http://127.0.0.1:8018`:

```powershell
python Task18.py --serve
```

Open `http://127.0.0.1:8018/docs` for the interactive API documentation.

## Example request

Replace `resume.txt` with a local UTF-8 TXT or text-based PDF file. Include a `Skills:` line in the job description for required skills:

```powershell
curl.exe -sS -X POST http://127.0.0.1:8018/analyze `
  -F "file=@resume.txt;type=text/plain" `
  -F "job_description=Data Analyst. Skills: Python, SQL, Tableau"
```

For pasted text instead of a file, use the JSON request example in `http://127.0.0.1:8018/docs`.

The bundled demo uses the following resume and job requirements:

```text
Resume: Mira Rao
        Skills: Python, SQL, Excel
        Built weekly SQL reports.

Job:    Data Analyst
        Skills: Python, SQL, Tableau
```

In rules mode, the expected response includes:

```json
{
  "candidate_name": null,
  "score": 67,
  "skills": ["Python", "SQL", "Excel"],
  "matched_skills": ["Python", "SQL"],
  "missing_skills": ["Tableau"],
  "reasoning": "2 of 3 required skills are mentioned in the resume. Each has equal weight.",
  "model": "Explicit skills only"
}
```

The response also includes `token_usage` and `estimated_cost_usd`; both are zero in rules mode.

## Five-minute demo

Use the built-in presenter mode, which pauses between the sample upload and the failure case:

1. **0:00–0:45 — Introduce:** explain that this is a local prototype that compares explicit skill mentions, not an automated hiring decision.
2. **0:45–1:30 — Start:** run `python Task18.py --present`; show the sample job and resume.
3. **1:30–3:30 — Successful upload:** press Enter at the prompt. Show the structured JSON, the `67/100` score, matched skills (`Python`, `SQL`), missing skill (`Tableau`), and equal-weight reasoning.
4. **3:30–4:30 — Failure case:** press Enter at the empty-upload prompt. Show HTTP `422` and `The uploaded file is empty.`
5. **4:30–5:00 — Close:** emphasize that a person must verify the skill evidence and make any consequential decision.

If you want to show a real resume, use a test document with permission and no unnecessary personal information; the built-in demo is deterministic and avoids using real applicant data.

## Limitations

- The score is a count of literal skill mentions with equal weights, not a measure of competence, experience, or job suitability. A mention may be negated, outdated, or unrelated.
- Synonyms, abbreviations, misspellings, context, proficiency, and transferable skills are not reliably understood by rules mode. Local-model extraction can also omit or misclassify information.
- A `Skills:` line in the job description is required for reliable scoring; the service returns HTTP `422` if it finds no required skills.
- Uploads are limited to 2 MiB. PDFs must be unencrypted, have at most 10 pages, and contain extractable text; scanned PDFs require OCR before submission. TXT must be UTF-8.
- The default rules provider does not extract a candidate name. The model provider may return a name, but it is checked against the resume text before inclusion.
- The demo's expected result is for its included sample only. Always inspect the extracted fields and evidence.

## Fairness and responsible use

This tool does not prevent bias. Resume content, job requirements, extraction errors, and keyword choices can all produce unfair or misleading results. Use consistent, job-related requirements; review the original resume and evidence; test the system for errors and disparate impacts before any real use; and never use its score as the sole basis for screening, ranking, or rejecting an applicant. Do not send sensitive applicant data to a system without appropriate authorization and safeguards.

## Demo discussion

**Can it be wrong?** Yes. It can miss a skill expressed with a synonym, count a skill mentioned in a negative or irrelevant context, or misread a PDF or model output. The score only indicates literal mentions of listed requirements. A human must verify the evidence against the original resume.

**How do you stop bias?** You cannot guarantee that bias is eliminated. Reduce risk by using only necessary, job-related criteria, keeping the score explainable, checking outputs against source documents, evaluating errors and disparate impacts across groups with appropriate safeguards, and requiring human review. Do not use this prototype as an automated hiring decision.
