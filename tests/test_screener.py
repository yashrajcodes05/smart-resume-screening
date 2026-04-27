"""
Unit Tests for Smart Resume Screening System
Run: python -m pytest tests/ -v
  or: python tests/test_screener.py
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.resume_screener import (
    ResumeScreener,
    clean_text, tokenize, extract_ngrams,
    extract_skills, extract_education, extract_experience_years,
    extract_email, extract_phone,
    compute_tf, cosine_similarity, skill_overlap_score,
    build_idf, compute_tfidf_vector,
)


# ─────────────────────────────────────────────
#  TEXT PREPROCESSING TESTS
# ─────────────────────────────────────────────

class TestPreprocessing(unittest.TestCase):

    def test_clean_text_lowercases(self):
        self.assertEqual(clean_text("Hello World"), "hello world")

    def test_clean_text_removes_special_chars(self):
        result = clean_text("hello@world! #test")
        self.assertNotIn("@", result)
        self.assertNotIn("!", result)

    def test_tokenize_removes_stopwords(self):
        tokens = tokenize("this is a machine learning project")
        self.assertNotIn("this", tokens)
        self.assertNotIn("is", tokens)
        self.assertNotIn("a", tokens)
        self.assertIn("machine", tokens)
        self.assertIn("learning", tokens)

    def test_tokenize_returns_list(self):
        result = tokenize("Python developer with experience")
        self.assertIsInstance(result, list)

    def test_ngrams(self):
        tokens = ["machine", "learning", "engineer"]
        bigrams = extract_ngrams(tokens, 2)
        self.assertIn("machine learning", bigrams)
        self.assertIn("learning engineer", bigrams)

    def test_ngrams_empty(self):
        result = extract_ngrams([], 2)
        self.assertEqual(result, [])


# ─────────────────────────────────────────────
#  FEATURE EXTRACTION TESTS
# ─────────────────────────────────────────────

class TestFeatureExtraction(unittest.TestCase):

    def test_extract_known_skill(self):
        skills = extract_skills("I have experience with Python and TensorFlow")
        self.assertIn("python", skills)
        self.assertIn("tensorflow", skills)

    def test_extract_skills_case_insensitive(self):
        skills = extract_skills("Expert in PYTHON and PYTORCH")
        self.assertIn("python", skills)
        self.assertIn("pytorch", skills)

    def test_extract_skills_no_false_positive(self):
        skills = extract_skills("I enjoy cooking and gardening")
        self.assertEqual(skills, [])

    def test_extract_education(self):
        edu = extract_education("Bachelor of Engineering in Computer Science")
        self.assertTrue(any(e in edu for e in ["bachelor", "engineering", "computer science"]))

    def test_extract_experience_years(self):
        exp = extract_experience_years("5 years of experience in machine learning")
        self.assertEqual(exp, 5)

    def test_extract_experience_years_none(self):
        exp = extract_experience_years("no experience mentioned here")
        self.assertIsNone(exp)

    def test_extract_email(self):
        email = extract_email("Contact: john.doe@example.com for more info")
        self.assertEqual(email, "john.doe@example.com")

    def test_extract_email_none(self):
        result = extract_email("No email in this text")
        self.assertIsNone(result)

    def test_extract_phone(self):
        phone = extract_phone("Call me at +91-9876543210")
        self.assertIsNotNone(phone)


# ─────────────────────────────────────────────
#  SIMILARITY & SCORING TESTS
# ─────────────────────────────────────────────

class TestSimilarity(unittest.TestCase):

    def test_cosine_similarity_identical(self):
        vec = {"python": 0.5, "ml": 0.3}
        sim = cosine_similarity(vec, vec)
        self.assertAlmostEqual(sim, 1.0, places=5)

    def test_cosine_similarity_zero(self):
        v1 = {"python": 0.5}
        v2 = {"java": 0.5}
        sim = cosine_similarity(v1, v2)
        self.assertAlmostEqual(sim, 0.0, places=5)

    def test_cosine_similarity_partial(self):
        v1 = {"python": 0.5, "ml": 0.3}
        v2 = {"python": 0.5, "java": 0.3}
        sim = cosine_similarity(v1, v2)
        self.assertGreater(sim, 0.0)
        self.assertLess(sim, 1.0)

    def test_skill_overlap_full(self):
        score = skill_overlap_score(["python", "ml", "sql"], ["python", "ml", "sql"])
        self.assertAlmostEqual(score, 1.0)

    def test_skill_overlap_none(self):
        score = skill_overlap_score(["java", "spring"], ["python", "ml"])
        self.assertAlmostEqual(score, 0.0)

    def test_skill_overlap_partial(self):
        score = skill_overlap_score(["python", "java"], ["python", "ml"])
        self.assertAlmostEqual(score, 0.5)

    def test_skill_overlap_empty_job(self):
        score = skill_overlap_score(["python"], [])
        self.assertAlmostEqual(score, 0.0)

    def test_compute_tf(self):
        tf = compute_tf(["python", "python", "ml"])
        self.assertAlmostEqual(tf["python"], 2/3, places=5)
        self.assertAlmostEqual(tf["ml"], 1/3, places=5)

    def test_build_idf(self):
        docs = ["python machine learning", "java spring boot", "python data science"]
        idf = build_idf(docs)
        # python appears in 2 of 3 docs → lower IDF than java (1 of 3)
        self.assertGreater(idf.get("java", 0), idf.get("python", 0))


# ─────────────────────────────────────────────
#  SCREENER END-TO-END TESTS
# ─────────────────────────────────────────────

class TestResumeScreener(unittest.TestCase):

    def setUp(self):
        self.screener = ResumeScreener()
        self.jd = """
        We need a Python developer with machine learning experience.
        Required: Python, scikit-learn, pandas, SQL, Git
        3 years of experience preferred.
        Bachelor's degree in Computer Science.
        """
        self.resumes = [
            {
                "name": "Alice",
                "text": "Alice | alice@test.com\nPython developer, machine learning, scikit-learn, pandas, SQL, Git\n3 years of experience\nBachelor Computer Science",
            },
            {
                "name": "Bob",
                "text": "Bob | bob@test.com\nJava developer, Spring Boot, MySQL\n2 years of experience\nBachelor Engineering",
            },
        ]

    def test_screen_returns_list(self):
        results = self.screener.screen(self.resumes, self.jd)
        self.assertIsInstance(results, list)
        self.assertEqual(len(results), 2)

    def test_screen_scores_in_range(self):
        results = self.screener.screen(self.resumes, self.jd)
        for r in results:
            self.assertGreaterEqual(r["score"], 0)
            self.assertLessEqual(r["score"], 100)

    def test_screen_sorted_descending(self):
        results = self.screener.screen(self.resumes, self.jd)
        scores = [r["score"] for r in results]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_alice_scores_higher_than_bob(self):
        results = self.screener.screen(self.resumes, self.jd)
        alice = next(r for r in results if r["name"] == "Alice")
        bob = next(r for r in results if r["name"] == "Bob")
        self.assertGreater(alice["score"], bob["score"])

    def test_top_n_filter(self):
        results = self.screener.screen(self.resumes, self.jd, top_n=1)
        self.assertEqual(len(results), 1)

    def test_min_score_filter(self):
        results = self.screener.screen(self.resumes, self.jd, min_score=999)
        self.assertEqual(len(results), 0)

    def test_result_has_required_keys(self):
        results = self.screener.screen(self.resumes, self.jd)
        required_keys = {"rank", "name", "score", "grade", "matched_skills", "missing_skills", "breakdown"}
        for r in results:
            for key in required_keys:
                self.assertIn(key, r)

    def test_rank_starts_at_1(self):
        results = self.screener.screen(self.resumes, self.jd)
        self.assertEqual(results[0]["rank"], 1)

    def test_analyze_resume(self):
        text = "Jane Doe | jane@test.com | +1-555-1234\n4 years of experience\nPython, machine learning\nBachelor Computer Science"
        analysis = self.screener.analyze_resume(text)
        self.assertIn("skills", analysis)
        self.assertIn("python", analysis["skills"])
        self.assertEqual(analysis["experience_years"], 4)

    def test_empty_resumes(self):
        results = self.screener.screen([], self.jd)
        self.assertEqual(results, [])


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🧪 Running Smart Resume Screening Tests...\n")
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestPreprocessing))
    suite.addTests(loader.loadTestsFromTestCase(TestFeatureExtraction))
    suite.addTests(loader.loadTestsFromTestCase(TestSimilarity))
    suite.addTests(loader.loadTestsFromTestCase(TestResumeScreener))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    print(f"\n{'✅ ALL TESTS PASSED' if result.wasSuccessful() else '❌ SOME TESTS FAILED'}")
    sys.exit(0 if result.wasSuccessful() else 1)
