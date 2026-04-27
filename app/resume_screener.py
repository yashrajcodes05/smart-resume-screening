"""
Smart Resume Screening System
Core NLP Engine for Resume Analysis and Job Matching
"""

import re
import json
import math
from collections import Counter
from typing import List, Dict, Tuple, Optional


# ─────────────────────────────────────────────
#  TEXT PREPROCESSING
# ─────────────────────────────────────────────

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "shall", "can", "need", "i", "we", "you",
    "he", "she", "it", "they", "this", "that", "these", "those", "as",
    "if", "then", "than", "so", "yet", "both", "either", "each", "more",
    "most", "other", "some", "such", "no", "not", "only", "same", "also",
    "just", "into", "through", "during", "before", "after", "above",
    "below", "between", "out", "up", "down", "our", "your", "their",
    "my", "its", "about", "against", "over", "under", "again", "further",
}

TECH_SKILLS = [
    # Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "ruby",
    "go", "rust", "swift", "kotlin", "php", "r", "matlab", "scala",
    # ML / AI
    "machine learning", "deep learning", "natural language processing",
    "nlp", "computer vision", "neural network", "reinforcement learning",
    "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn",
    "transformers", "bert", "gpt", "llm", "hugging face",
    # Data
    "pandas", "numpy", "matplotlib", "seaborn", "plotly", "spark",
    "hadoop", "sql", "mysql", "postgresql", "mongodb", "redis",
    "data analysis", "data science", "data engineering", "etl",
    "tableau", "power bi", "excel",
    # Web / Backend
    "django", "flask", "fastapi", "react", "angular", "vue", "node.js",
    "restful", "graphql", "microservices", "docker", "kubernetes",
    # Cloud
    "aws", "azure", "gcp", "google cloud", "cloud computing",
    # Tools
    "git", "github", "gitlab", "linux", "bash", "ci/cd", "jenkins",
    "agile", "scrum", "jira",
]

EDUCATION_KEYWORDS = [
    "bachelor", "master", "phd", "doctorate", "b.tech", "m.tech",
    "b.e", "m.e", "bsc", "msc", "mba", "engineering", "computer science",
    "information technology", "data science", "statistics", "mathematics",
]

EXPERIENCE_PATTERNS = [
    r'(\d+)\+?\s*years?\s+(?:of\s+)?experience',
    r'experience\s+of\s+(\d+)\+?\s*years?',
    r'(\d+)\+?\s*years?\s+(?:of\s+)?(?:work|professional|industry)',
]


def clean_text(text: str) -> str:
    """Remove special characters, extra whitespace, normalize text."""
    text = text.lower()
    text = re.sub(r'[^\w\s\.\+\#]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def tokenize(text: str) -> List[str]:
    """Split cleaned text into tokens, remove stopwords."""
    tokens = clean_text(text).split()
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


def extract_ngrams(tokens: List[str], n: int = 2) -> List[str]:
    """Create n-grams from token list."""
    return [' '.join(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]


# ─────────────────────────────────────────────
#  FEATURE EXTRACTION
# ─────────────────────────────────────────────

def extract_skills(text: str) -> List[str]:
    """Extract known technical skills from text."""
    text_lower = text.lower()
    found = []
    for skill in TECH_SKILLS:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found.append(skill)
    return found


def extract_education(text: str) -> List[str]:
    """Extract education-related keywords."""
    text_lower = text.lower()
    found = []
    for edu in EDUCATION_KEYWORDS:
        if edu in text_lower:
            found.append(edu)
    return found


def extract_experience_years(text: str) -> Optional[int]:
    """Try to extract years of experience from text."""
    text_lower = text.lower()
    for pattern in EXPERIENCE_PATTERNS:
        match = re.search(pattern, text_lower)
        if match:
            return int(match.group(1))
    return None


def extract_email(text: str) -> Optional[str]:
    """Extract email address."""
    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    """Extract phone number."""
    match = re.search(r'[\+\(]?[0-9][0-9\s\-\(\)]{7,}[0-9]', text)
    return match.group(0).strip() if match else None


def extract_name(text: str) -> str:
    """Heuristic: first non-empty line is often the candidate's name."""
    for line in text.strip().split('\n'):
        line = line.strip()
        if line and len(line.split()) <= 5 and not any(c.isdigit() for c in line):
            return line
    return "Unknown Candidate"


# ─────────────────────────────────────────────
#  TF-IDF SIMILARITY
# ─────────────────────────────────────────────

def compute_tf(tokens: List[str]) -> Dict[str, float]:
    """Term frequency: count / total."""
    count = Counter(tokens)
    total = len(tokens) if tokens else 1
    return {term: freq / total for term, freq in count.items()}


def compute_tfidf_vector(text: str, idf: Dict[str, float]) -> Dict[str, float]:
    """Build TF-IDF vector for a document."""
    tokens = tokenize(text)
    bigrams = extract_ngrams(tokens, 2)
    all_tokens = tokens + bigrams
    tf = compute_tf(all_tokens)
    return {term: tf_val * idf.get(term, 1.0) for term, tf_val in tf.items()}


def build_idf(documents: List[str]) -> Dict[str, float]:
    """Compute IDF across a corpus of documents."""
    N = len(documents)
    doc_freq: Dict[str, int] = Counter()
    for doc in documents:
        tokens = set(tokenize(doc))
        bigrams = set(extract_ngrams(list(tokens), 2))
        for term in tokens | bigrams:
            doc_freq[term] += 1
    return {
        term: math.log((N + 1) / (freq + 1)) + 1
        for term, freq in doc_freq.items()
    }


def cosine_similarity(vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
    """Cosine similarity between two TF-IDF vectors."""
    common = set(vec1) & set(vec2)
    if not common:
        return 0.0
    dot = sum(vec1[t] * vec2[t] for t in common)
    mag1 = math.sqrt(sum(v ** 2 for v in vec1.values()))
    mag2 = math.sqrt(sum(v ** 2 for v in vec2.values()))
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return dot / (mag1 * mag2)


# ─────────────────────────────────────────────
#  SCORING ENGINE
# ─────────────────────────────────────────────

def skill_overlap_score(resume_skills: List[str], job_skills: List[str]) -> float:
    """Jaccard-style skill overlap score (0–1)."""
    if not job_skills:
        return 0.0
    resume_set = set(resume_skills)
    job_set = set(job_skills)
    matched = resume_set & job_set
    return len(matched) / len(job_set)


def experience_score(resume_exp: Optional[int], required_exp: Optional[int]) -> float:
    """Score based on years of experience."""
    if required_exp is None:
        return 1.0  # No requirement → full score
    if resume_exp is None:
        return 0.5  # Unknown → partial score
    if resume_exp >= required_exp:
        return 1.0
    return resume_exp / required_exp


def education_score(resume_edu: List[str], job_edu: List[str]) -> float:
    """Score based on education keyword overlap."""
    if not job_edu:
        return 1.0
    matched = set(resume_edu) & set(job_edu)
    return len(matched) / len(job_edu) if job_edu else 1.0


def compute_final_score(
    tfidf_sim: float,
    skill_sim: float,
    exp_sim: float,
    edu_sim: float,
    weights: Dict[str, float] = None,
) -> float:
    """Weighted composite score."""
    if weights is None:
        weights = {
            "tfidf": 0.35,
            "skills": 0.40,
            "experience": 0.15,
            "education": 0.10,
        }
    score = (
        weights["tfidf"] * tfidf_sim
        + weights["skills"] * skill_sim
        + weights["experience"] * exp_sim
        + weights["education"] * edu_sim
    )
    return round(min(score * 100, 100), 2)


# ─────────────────────────────────────────────
#  MAIN SCREENER CLASS
# ─────────────────────────────────────────────

class ResumeScreener:
    """
    Main screening engine.
    Usage:
        screener = ResumeScreener()
        results  = screener.screen(resumes, job_description)
    """

    def __init__(self, weights: Dict[str, float] = None):
        self.weights = weights or {
            "tfidf": 0.35,
            "skills": 0.40,
            "experience": 0.15,
            "education": 0.10,
        }

    # ── Public API ──────────────────────────────

    def screen(
        self,
        resumes: List[Dict],
        job_description: str,
        top_n: int = None,
        min_score: float = 0.0,
    ) -> List[Dict]:
        """
        Screen a list of resume dicts against a job description.

        Parameters
        ----------
        resumes : list of dicts with at least a 'text' key
        job_description : str — full JD text
        top_n : return only top N candidates (None = all)
        min_score : filter out candidates below this threshold (0–100)

        Returns
        -------
        Sorted list of result dicts.
        """
        all_texts = [r["text"] for r in resumes] + [job_description]
        idf = build_idf(all_texts)
        job_vec = compute_tfidf_vector(job_description, idf)
        job_skills = extract_skills(job_description)
        job_edu = extract_education(job_description)
        job_exp = extract_experience_years(job_description)

        results = []
        for resume in resumes:
            result = self._evaluate(resume, job_vec, idf, job_skills, job_edu, job_exp)
            results.append(result)

        results.sort(key=lambda x: x["score"], reverse=True)

        if min_score > 0:
            results = [r for r in results if r["score"] >= min_score]
        if top_n:
            results = results[:top_n]

        # Add rank
        for i, r in enumerate(results, 1):
            r["rank"] = i

        return results

    def analyze_resume(self, resume_text: str) -> Dict:
        """Return a structured analysis of a single resume."""
        return {
            "name": extract_name(resume_text),
            "email": extract_email(resume_text),
            "phone": extract_phone(resume_text),
            "skills": extract_skills(resume_text),
            "education": extract_education(resume_text),
            "experience_years": extract_experience_years(resume_text),
            "word_count": len(resume_text.split()),
        }

    # ── Internal helpers ─────────────────────────

    def _evaluate(
        self,
        resume: Dict,
        job_vec: Dict[str, float],
        idf: Dict[str, float],
        job_skills: List[str],
        job_edu: List[str],
        job_exp: Optional[int],
    ) -> Dict:
        text = resume.get("text", "")
        resume_vec = compute_tfidf_vector(text, idf)
        resume_skills = extract_skills(text)
        resume_edu = extract_education(text)
        resume_exp = extract_experience_years(text)

        tfidf_sim = cosine_similarity(resume_vec, job_vec)
        skill_sim = skill_overlap_score(resume_skills, job_skills)
        exp_sim = experience_score(resume_exp, job_exp)
        edu_sim = education_score(resume_edu, job_edu)

        matched_skills = list(set(resume_skills) & set(job_skills))
        missing_skills = list(set(job_skills) - set(resume_skills))

        score = compute_final_score(tfidf_sim, skill_sim, exp_sim, edu_sim, self.weights)

        return {
            "rank": 0,
            "name": resume.get("name") or extract_name(text),
            "email": resume.get("email") or extract_email(text),
            "score": score,
            "grade": self._grade(score),
            "tfidf_similarity": round(tfidf_sim * 100, 2),
            "skill_match_pct": round(skill_sim * 100, 2),
            "experience_years": resume_exp,
            "education": resume_edu,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "resume_skills": resume_skills,
            "breakdown": {
                "tfidf": round(tfidf_sim, 4),
                "skills": round(skill_sim, 4),
                "experience": round(exp_sim, 4),
                "education": round(edu_sim, 4),
            },
        }

    @staticmethod
    def _grade(score: float) -> str:
        if score >= 85:
            return "Excellent ★★★"
        elif score >= 70:
            return "Good ★★"
        elif score >= 50:
            return "Average ★"
        else:
            return "Below Average"
