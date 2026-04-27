# 🎯 Smart Resume Screening System

> An AI-powered resume screening system that analyzes resumes, extracts features using NLP, and ranks candidates against job descriptions — built with **pure Python** (no heavy ML frameworks required).

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![NLP](https://img.shields.io/badge/NLP-TF--IDF%20%2B%20Cosine%20Similarity-green)
![Flask](https://img.shields.io/badge/Web%20App-Flask-red?logo=flask)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Tests](https://img.shields.io/badge/Tests-27%20passing-brightgreen)

---

## 📌 Project Overview

The **Smart Resume Screening System** automates the recruitment process by:

- Parsing resumes in `.txt`, `.pdf`, and `.docx` formats
- Extracting skills, education, experience, email, and phone
- Scoring each resume against a job description using **TF-IDF + Cosine Similarity**
- Ranking candidates by a weighted composite score
- Generating reports as **CLI tables**, **JSON**, and **HTML**

### Core NLP Pipeline

```
Resume Text → Clean & Tokenize → Extract Features → TF-IDF Vectors
                                                            ↓
Job Description ──────────────────────────────→ Cosine Similarity
                                                            ↓
                                              Weighted Score (0–100)
                                                            ↓
                                              Ranked Candidates List
```

### Scoring Formula

| Component         | Weight | Description                          |
|-------------------|--------|--------------------------------------|
| TF-IDF Similarity | 35%    | Overall semantic text match          |
| Skill Match       | 40%    | Matched technical skills vs required |
| Experience        | 15%    | Years of experience vs required      |
| Education         | 10%    | Education keyword overlap            |

---

## 🗂️ Project Structure

```
smart-resume-screening/
│
├── main.py                    # ← CLI entry point (run this!)
├── requirements.txt           # Dependencies
├── README.md
├── .gitignore
│
├── app/
│   ├── __init__.py
│   ├── resume_screener.py     # Core NLP engine (TF-IDF, scoring)
│   ├── parser.py              # File parser (PDF, DOCX, TXT)
│   ├── report.py              # Output: CLI table, JSON, HTML
│   └── web_app.py             # Flask web interface
│
├── data/
│   ├── sample_resumes/        # Sample .txt resume files
│   │   ├── priya_sharma.txt
│   │   └── rahul_gupta.txt
│   └── sample_jobs/           # Sample job descriptions
│       └── ml_engineer.txt
│
├── tests/
│   └── test_screener.py       # 27 unit tests
│
└── output/                    # Generated reports (auto-created)
    ├── results.json
    └── report.html
```

---

## ⚡ Quick Start — Step by Step

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/smart-resume-screening.git
cd smart-resume-screening
```

### Step 2: Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
# Minimal install (CLI only — uses Python standard library only)
pip install -r requirements.txt

# Or minimal:
pip install flask pdfminer.six python-docx pytest
```

> ✅ **The core engine works with zero external dependencies!**
> Flask, pdfminer, python-docx are optional for web UI and file parsing.

### Step 4: Run the Demo (No Files Needed!)

```bash
python main.py
```

This runs 5 built-in sample resumes against a Machine Learning Engineer JD and shows:
- Ranked results table in terminal
- Detailed breakdown for top 3 candidates
- Saves `output/demo_report.html` and `output/demo_results.json`

**Open the HTML report:**
```bash
# Windows
start output/demo_report.html

# macOS
open output/demo_report.html

# Linux
xdg-open output/demo_report.html
```

---

## 🖥️ Usage

### CLI Mode — Screen Your Own Files

```bash
# Basic usage
python main.py --resumes data/sample_resumes --jd data/sample_jobs/ml_engineer.txt

# With filters
python main.py --resumes ./resumes --jd ./jd.txt --top 5 --min-score 60

# Arguments
#   --resumes    Path to folder containing resume files (.txt, .pdf, .docx)
#   --jd         Path to job description file (.txt)
#   --top N      Return only top N candidates
#   --min-score  Minimum score threshold (0–100), e.g. 50
#   --demo       Run built-in demo
```

### Web App Mode

```bash
python app/web_app.py
```

Then open: **http://localhost:5000**

You can:
- Paste a job description
- Upload multiple resume files
- See ranked results with visual score bars instantly

### Run Unit Tests

```bash
# Run all 27 tests
python -m pytest tests/ -v

# Or directly
python tests/test_screener.py
```

---

## 📦 Use as a Python Library

```python
from app.resume_screener import ResumeScreener

screener = ResumeScreener()

resumes = [
    {"name": "Alice", "text": "Python developer with 4 years machine learning NLP experience..."},
    {"name": "Bob",   "text": "Java developer with Spring Boot REST API experience..."},
]

job_description = """
Machine Learning Engineer needed. Required: Python, TensorFlow, NLP, 3 years experience.
"""

results = screener.screen(resumes, job_description, top_n=5, min_score=30)

for r in results:
    print(f"#{r['rank']} {r['name']} — {r['score']}% ({r['grade']})")
    print(f"   Matched skills: {r['matched_skills']}")
```

### Analyze a Single Resume

```python
analysis = screener.analyze_resume(resume_text)
print(analysis)
# {
#   "name": "Alice",
#   "email": "alice@example.com",
#   "phone": "+91-9876543210",
#   "skills": ["python", "tensorflow", "nlp", ...],
#   "education": ["bachelor", "computer science"],
#   "experience_years": 4,
#   "word_count": 312
# }
```

### Custom Scoring Weights

```python
screener = ResumeScreener(weights={
    "tfidf": 0.25,      # reduce text similarity weight
    "skills": 0.50,     # boost skill matching
    "experience": 0.15,
    "education": 0.10,
})
```

---

## 🔑 Key Concepts Explained

### TF-IDF (Term Frequency–Inverse Document Frequency)
Each word gets a score based on how often it appears in a resume (TF) vs. how rare it is across all resumes (IDF). This ensures common words like "the" get low scores while job-specific terms like "TensorFlow" score high.

### Cosine Similarity
Both the resume and JD are converted to TF-IDF vectors in high-dimensional space. Cosine similarity measures the angle between them — 1.0 means identical, 0.0 means completely different.

### Skill Extraction
A curated list of 60+ technical skills is matched using regex word-boundary patterns, so "Python" matches "python" and "PYTHON" but not "pythonic".

### Bigram Support
Two-word phrases like "machine learning", "natural language processing", "deep learning" are extracted as single units so they carry more weight than individual words.

---

## 📊 Output Examples

### Terminal Output
```
===========================================================================
  🎯  SMART RESUME SCREENING RESULTS
  📋  Position: Machine Learning Engineer
  📅  2024-12-15 14:32
===========================================================================
Rank  Candidate              Score    Grade              Skill Match    Exp
---------------------------------------------------------------------------
1     Ananya Patel           78.4%   Good ★★                   80%    5yr
2     Priya Sharma           72.1%   Good ★★                   70%    4yr
3     Vikram Nair            48.3%   Average ★                 40%    1yr
4     Rahul Gupta            22.7%   Below Average             10%    2yr
5     Sneha Reddy             8.1%   Below Average              0%    N/A
```

### Grading Scale
| Score Range | Grade         |
|-------------|---------------|
| 85 – 100    | Excellent ★★★ |
| 70 – 84     | Good ★★        |
| 50 – 69     | Average ★      |
| 0 – 49      | Below Average  |

---

## 🚀 Extending the Project

Ideas to make it even better:

- [ ] Add **spaCy** for Named Entity Recognition (better name/org extraction)
- [ ] Integrate **Sentence Transformers** (semantic similarity via BERT embeddings)
- [ ] Add **database storage** (SQLite/PostgreSQL) to track candidate history
- [ ] Build a **REST API** with authentication for multi-recruiter use
- [ ] Add **CSV export** for Excel-compatible reports
- [ ] Implement **bias detection** to flag potentially biased JD language

---

## 🧪 Tech Stack

| Layer         | Technology                          |
|---------------|-------------------------------------|
| Language      | Python 3.8+                         |
| NLP Core      | Custom TF-IDF (stdlib only)         |
| File Parsing  | pdfminer.six, python-docx           |
| Web Interface | Flask                               |
| Testing       | unittest / pytest                   |
| Reports       | HTML, JSON                          |

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 👤 Author

**Your Name**
- GitHub: [@YOUR_USERNAME](https://github.com/YOUR_USERNAME)
- LinkedIn: [linkedin.com/in/your-profile](https://linkedin.com/in/your-profile)
- Email: your.email@example.com

---

> ⭐ If this project helped you, please give it a star on GitHub!
