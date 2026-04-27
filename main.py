#!/usr/bin/env python3
"""
Smart Resume Screening System
CLI entrypoint — run this file to screen resumes.

Usage examples:
  python main.py                          # Demo mode with built-in samples
  python main.py --resumes data/sample_resumes --jd data/sample_jobs/ml_engineer.txt
  python main.py --resume-dir ./resumes --jd ./jd.txt --top 5 --min-score 50
  python main.py --demo
"""

import argparse
import os
import sys

# Make sure app/ is importable
sys.path.insert(0, os.path.dirname(__file__))

from app.resume_screener import ResumeScreener
from app.parser import parse_resume_folder, parse_resume_file
from app.report import print_results_table, print_candidate_detail, export_json, export_html


# ─────────────────────────────────────────────
#  BUILT-IN SAMPLE DATA (no files needed)
# ─────────────────────────────────────────────

SAMPLE_JD = """
Job Title: Machine Learning Engineer

We are looking for a skilled Machine Learning Engineer with 3+ years of experience.

Required Skills:
- Python, machine learning, deep learning
- TensorFlow or PyTorch
- Natural Language Processing (NLP)
- SQL and data analysis
- Scikit-learn, pandas, numpy
- Git and version control
- Docker and cloud platforms (AWS or GCP)

Responsibilities:
- Build and deploy ML models for production
- Perform text preprocessing and feature extraction
- Collaborate with data engineers on ETL pipelines
- Write clean, well-documented Python code

Education: Bachelor's degree in Computer Science, Data Science, or related field.
"""

SAMPLE_RESUMES = [
    {
        "name": "Priya Sharma",
        "email": "priya.sharma@email.com",
        "text": """
        Priya Sharma
        priya.sharma@email.com | +91-9876543210

        OBJECTIVE
        Experienced ML Engineer with 4 years of experience in machine learning and NLP.

        SKILLS
        Python, TensorFlow, PyTorch, Scikit-learn, Pandas, NumPy, SQL, NLP,
        Natural Language Processing, deep learning, Docker, AWS, Git, data analysis,
        text preprocessing, feature extraction, machine learning

        EXPERIENCE
        Senior ML Engineer | DataTech Solutions | 2021–Present (3 years experience)
        - Built NLP pipelines for sentiment analysis using BERT
        - Deployed deep learning models on AWS using Docker
        - Performed extensive data analysis with pandas and numpy

        EDUCATION
        B.Tech Computer Science | BITS Pilani | 2020
        """,
    },
    {
        "name": "Rahul Gupta",
        "email": "rahul.gupta@email.com",
        "text": """
        Rahul Gupta
        rahul.gupta@email.com | +91-9123456789

        SUMMARY
        Backend developer with 2 years of experience in web development.

        SKILLS
        Java, Spring Boot, MySQL, REST APIs, Git, Docker, JavaScript, React

        EXPERIENCE
        Software Engineer | WebCorp | 2022–Present
        - Built REST APIs with Spring Boot
        - Managed MySQL databases
        - Deployed applications using Docker

        EDUCATION
        B.E. Information Technology | Pune University | 2022
        """,
    },
    {
        "name": "Ananya Patel",
        "email": "ananya.patel@email.com",
        "text": """
        Ananya Patel
        ananya.patel@email.com

        PROFILE
        Data Scientist with 5 years of experience in machine learning and statistical modeling.

        TECHNICAL SKILLS
        Python, machine learning, scikit-learn, pandas, numpy, matplotlib, SQL,
        deep learning, TensorFlow, natural language processing, NLP, data analysis,
        Git, Jupyter, AWS, GCP, feature extraction

        WORK HISTORY
        Lead Data Scientist | Analytics Co. | 2019–Present (5 years experience)
        - Designed ML pipelines for customer churn prediction
        - Built NLP models for text classification
        - Performed data analysis and feature extraction on large datasets

        EDUCATION
        M.Sc. Data Science | IIT Bombay | 2019
        Bachelor of Science Mathematics | Mumbai University | 2017
        """,
    },
    {
        "name": "Vikram Nair",
        "email": "vikram.nair@email.com",
        "text": """
        Vikram Nair
        vikram.nair@email.com | +91-9988776655

        ABOUT ME
        Fresh graduate with 1 year internship experience. Passionate about AI and ML.

        SKILLS
        Python, machine learning, scikit-learn, pandas, NumPy, SQL, Git,
        deep learning (beginner), TensorFlow (beginner), data analysis

        EXPERIENCE
        ML Intern | StartupAI | 2023 (1 year experience)
        - Assisted in building classification models
        - Performed data preprocessing and analysis

        EDUCATION
        B.Tech Computer Science | VIT Vellore | 2024
        """,
    },
    {
        "name": "Sneha Reddy",
        "email": "sneha.reddy@email.com",
        "text": """
        Sneha Reddy
        sneha.reddy@email.com

        SUMMARY
        Marketing professional with expertise in digital marketing and content creation.

        SKILLS
        SEO, Google Ads, social media marketing, content writing, Excel, PowerPoint,
        email campaigns, HubSpot, Canva, WordPress

        EXPERIENCE
        Digital Marketing Manager | BrandX | 2020–Present
        - Managed paid advertising campaigns
        - Created content for social media

        EDUCATION
        MBA Marketing | Delhi University | 2020
        """,
    },
]


# ─────────────────────────────────────────────
#  RUNNER
# ─────────────────────────────────────────────

def run_demo():
    """Run built-in demo without any files."""
    print("\n" + "=" * 55)
    print("  🚀  Smart Resume Screening System — DEMO MODE")
    print("=" * 55)
    print("  Using 5 built-in sample resumes + sample ML Engineer JD\n")

    screener = ResumeScreener()
    results = screener.screen(
        resumes=SAMPLE_RESUMES,
        job_description=SAMPLE_JD,
        top_n=None,
        min_score=0,
    )

    print_results_table(results, job_title="Machine Learning Engineer")

    print("\n📌 DETAILED BREAKDOWN — Top 3 Candidates:\n")
    for r in results[:3]:
        print_candidate_detail(r)

    os.makedirs("output", exist_ok=True)
    export_json(results, "output/demo_results.json", job_title="Machine Learning Engineer")
    export_html(results, "output/demo_report.html", job_title="Machine Learning Engineer")
    print("\n  ✅ Open output/demo_report.html in your browser for a visual report!\n")


def run_from_files(args):
    """Run screening from actual resume files."""
    screener = ResumeScreener()

    # Load JD
    if not os.path.isfile(args.jd):
        print(f"  ❌ JD file not found: {args.jd}")
        sys.exit(1)
    job_description = open(args.jd, encoding="utf-8").read()
    job_title = os.path.splitext(os.path.basename(args.jd))[0].replace("_", " ").title()

    # Load resumes
    if args.resumes:
        if not os.path.isdir(args.resumes):
            print(f"  ❌ Resume directory not found: {args.resumes}")
            sys.exit(1)
        resumes = parse_resume_folder(args.resumes)
    else:
        print("  ❌ Please provide --resumes <folder> or run --demo")
        sys.exit(1)

    if not resumes:
        print(f"  ❌ No resume files found in {args.resumes}")
        sys.exit(1)

    print(f"\n  📂 Found {len(resumes)} resumes  |  📋 JD: {job_title}\n")

    results = screener.screen(
        resumes=resumes,
        job_description=job_description,
        top_n=args.top,
        min_score=args.min_score,
    )

    print_results_table(results, job_title=job_title)

    if args.detail:
        print("\n📌 DETAILED BREAKDOWN:\n")
        for r in results[:3]:
            print_candidate_detail(r)

    os.makedirs("output", exist_ok=True)
    export_json(results, f"output/{job_title.replace(' ','_')}_results.json", job_title=job_title)
    export_html(results, f"output/{job_title.replace(' ','_')}_report.html", job_title=job_title)


# ─────────────────────────────────────────────
#  CLI ARGUMENT PARSER
# ─────────────────────────────────────────────

def parse_args():
    parser = argparse.ArgumentParser(
        description="Smart Resume Screening System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                          Run built-in demo
  python main.py --demo                   Same as above
  python main.py --resumes ./resumes --jd ./jd.txt
  python main.py --resumes ./resumes --jd ./jd.txt --top 5 --min-score 60
        """,
    )
    parser.add_argument("--demo", action="store_true", help="Run built-in demo mode")
    parser.add_argument("--resumes", type=str, help="Path to folder containing resume files")
    parser.add_argument("--jd", type=str, help="Path to job description file (.txt)")
    parser.add_argument("--top", type=int, default=None, help="Return top N candidates only")
    parser.add_argument("--min-score", type=float, default=0.0, help="Minimum score threshold (0-100)")
    parser.add_argument("--detail", action="store_true", default=True, help="Show detailed breakdown")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if args.demo or (not args.resumes and not args.jd):
        run_demo()
    else:
        run_from_files(args)
