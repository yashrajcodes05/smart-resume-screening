"""
Smart Resume Screening System — Flask Web App
Run: python app.py
Visit: http://localhost:5000
"""

import os
import sys
import json
import tempfile
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.resume_screener import ResumeScreener
from app.parser import parse_resume_file

try:
    from flask import Flask, request, render_template_string, jsonify, redirect, url_for
except ImportError:
    print("\n❌ Flask not installed. Run: pip install flask\n")
    sys.exit(1)

app = Flask(__name__)
app.secret_key = "resume-screening-secret-2024"
UPLOAD_FOLDER = tempfile.mkdtemp()
screener = ResumeScreener()


# ─── HTML TEMPLATE ─────────────────────────────────────────────────────────────
HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Smart Resume Screener</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',system-ui,sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh}
.navbar{background:#1e293b;border-bottom:1px solid #334155;padding:1rem 2rem;display:flex;align-items:center;gap:.75rem}
.navbar h1{font-size:1.25rem;color:#f8fafc;font-weight:600}
.navbar span{font-size:1.4rem}
.container{max-width:960px;margin:2rem auto;padding:0 1.5rem}
.card{background:#1e293b;border:1px solid #334155;border-radius:12px;padding:1.75rem;margin-bottom:1.5rem}
.card h2{font-size:1rem;font-weight:600;color:#94a3b8;text-transform:uppercase;letter-spacing:.06em;margin-bottom:1.25rem}
label{display:block;font-size:.85rem;color:#94a3b8;margin-bottom:.4rem;margin-top:1rem}
label:first-of-type{margin-top:0}
textarea,input[type=file]{width:100%;background:#0f172a;border:1px solid #334155;border-radius:8px;color:#e2e8f0;padding:.75rem 1rem;font-size:.9rem;outline:none;transition:border .2s}
textarea{min-height:180px;resize:vertical;font-family:inherit}
textarea:focus,input:focus{border-color:#6366f1}
.btn{display:inline-flex;align-items:center;gap:.5rem;background:#6366f1;color:#fff;border:none;border-radius:8px;padding:.75rem 1.5rem;font-size:.95rem;font-weight:600;cursor:pointer;transition:background .2s;margin-top:1.25rem}
.btn:hover{background:#4f46e5}
.btn-sm{padding:.4rem .9rem;font-size:.8rem;margin:0}
.results-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:1.25rem}
.result-card{background:#162032;border:1px solid #334155;border-radius:10px;overflow:hidden}
.rc-header{display:flex;align-items:center;gap:.75rem;padding:1rem 1.25rem;background:#1e293b;border-bottom:1px solid #334155}
.rc-rank{font-size:1.2rem;font-weight:700;color:#475569;min-width:2rem}
.rc-info h3{font-size:1rem;color:#f1f5f9}
.rc-info small{font-size:.78rem;color:#64748b}
.badge{margin-left:auto;border-radius:6px;padding:.4rem .7rem;text-align:center;font-weight:700;font-size:1rem;min-width:70px}
.badge small{display:block;font-size:.6rem;font-weight:400}
.rc-body{padding:1.1rem 1.25rem}
.bar-row{display:flex;align-items:center;gap:.5rem;margin-bottom:.45rem;font-size:.82rem}
.bar-row span{min-width:55px;color:#64748b}
.bar{flex:1;background:#1e293b;border-radius:4px;height:7px;overflow:hidden}
.fill{height:100%;border-radius:4px}
.bar-row b{min-width:38px;text-align:right;color:#94a3b8;font-size:.79rem}
.skills{margin-top:.8rem;display:flex;flex-wrap:wrap;gap:.3rem}
.sk{display:inline-block;padding:.18rem .5rem;border-radius:4px;font-size:.7rem}
.sk-match{background:#064e3b;color:#34d399;border:1px solid #10b981}
.sk-miss{background:#450a0a;color:#f87171;border:1px solid #ef4444}
.empty{text-align:center;padding:3rem;color:#475569}
.error{background:#450a0a;border:1px solid #ef4444;color:#fca5a5;border-radius:8px;padding:.75rem 1.25rem;margin-bottom:1rem;font-size:.9rem}
.tip{background:#1e3a5f;border:1px solid #2563eb;color:#93c5fd;border-radius:8px;padding:.75rem 1.25rem;margin-bottom:1rem;font-size:.85rem}
</style>
</head>
<body>
<div class="navbar"><span>🎯</span><h1>Smart Resume Screening System</h1></div>
<div class="container">

{% if error %}<div class="error">⚠️ {{ error }}</div>{% endif %}
<div class="tip">💡 Paste your job description and upload resume files (TXT preferred for demo). Results are ranked by AI match score.</div>

<div class="card">
  <h2>📋 Configure Screening</h2>
  <form method="POST" action="/screen" enctype="multipart/form-data">
    <label>Job Title</label>
    <input type="text" name="job_title" placeholder="e.g. Machine Learning Engineer" style="height:42px;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#e2e8f0;padding:0 1rem;width:100%;font-size:.9rem;outline:none" value="{{ job_title or '' }}">
    <label>Job Description *</label>
    <textarea name="job_description" placeholder="Paste the full job description here...">{{ job_description or '' }}</textarea>
    <label>Upload Resumes * (.txt, .pdf, .docx — multiple allowed)</label>
    <input type="file" name="resumes" multiple accept=".txt,.pdf,.docx">
    <button class="btn" type="submit">🔍 Screen Resumes</button>
  </form>
</div>

{% if results %}
<div class="card">
  <h2>🏆 Results — {{ results|length }} Candidates for "{{ job_title or 'Position' }}"</h2>
  <div class="results-grid">
  {% for r in results %}
  {% set score = r.score %}
  {% set color = '#10b981' if score >= 85 else ('#3b82f6' if score >= 70 else ('#f59e0b' if score >= 50 else '#ef4444')) %}
  <div class="result-card">
    <div class="rc-header">
      <div class="rc-rank">#{{ r.rank }}</div>
      <div class="rc-info">
        <h3>{{ r.name or 'Unknown' }}</h3>
        <small>{{ r.email or 'No email' }}</small>
      </div>
      <div class="badge" style="background:{{ color }};color:#fff">
        {{ r.score }}%<small>{{ r.grade }}</small>
      </div>
    </div>
    <div class="rc-body">
      <div class="bar-row"><span>TF-IDF</span><div class="bar"><div class="fill" style="width:{{ (r.breakdown.tfidf*100)|round|int }}%;background:#6366f1"></div></div><b>{{ (r.breakdown.tfidf*100)|round|int }}%</b></div>
      <div class="bar-row"><span>Skills</span><div class="bar"><div class="fill" style="width:{{ r.skill_match_pct|round|int }}%;background:#10b981"></div></div><b>{{ r.skill_match_pct|round|int }}%</b></div>
      <div class="bar-row"><span>Exp</span><div class="bar"><div class="fill" style="width:{{ [((r.experience_years or 0)/5*100),100]|min|round|int }}%;background:#f59e0b"></div></div><b>{{ r.experience_years or 'N/A' }}yr</b></div>
      <div class="skills">
        {% for s in r.matched_skills[:6] %}<span class="sk sk-match">✓ {{ s }}</span>{% endfor %}
        {% for s in r.missing_skills[:4] %}<span class="sk sk-miss">✗ {{ s }}</span>{% endfor %}
      </div>
    </div>
  </div>
  {% endfor %}
  </div>
</div>
{% endif %}

</div>
</body>
</html>"""


@app.route("/", methods=["GET"])
def index():
    return render_template_string(HTML, results=None, error=None)


@app.route("/screen", methods=["POST"])
def screen():
    job_description = request.form.get("job_description", "").strip()
    job_title = request.form.get("job_title", "Position").strip()
    files = request.files.getlist("resumes")

    if not job_description:
        return render_template_string(HTML, results=None, error="Please enter a job description.", job_title=job_title)
    if not files or all(f.filename == "" for f in files):
        return render_template_string(HTML, results=None, error="Please upload at least one resume file.", job_title=job_title, job_description=job_description)

    resumes = []
    for f in files:
        if f.filename:
            ext = os.path.splitext(f.filename)[1].lower()
            tmp_path = os.path.join(UPLOAD_FOLDER, f.filename)
            f.save(tmp_path)
            try:
                text = parse_resume_file(tmp_path)
            except Exception as e:
                text = f.stream.read().decode("utf-8", errors="ignore")
            resumes.append({"name": f.filename.replace("_", " ").replace(".txt","").replace(".pdf","").replace(".docx","").title(), "text": text})

    results = screener.screen(resumes=resumes, job_description=job_description)
    return render_template_string(HTML, results=results, job_title=job_title, job_description=job_description, error=None)


@app.route("/api/screen", methods=["POST"])
def api_screen():
    """JSON API endpoint."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "JSON body required"}), 400
    resumes = data.get("resumes", [])
    jd = data.get("job_description", "")
    if not resumes or not jd:
        return jsonify({"error": "resumes and job_description required"}), 400
    results = screener.screen(resumes=resumes, job_description=jd)
    return jsonify({"results": results, "total": len(results)})


if __name__ == "__main__":
    import webbrowser
    print("\n🚀 Starting Smart Resume Screening Web App...")
    print("   Visit: http://localhost:5000\n")
    webbrowser.open("http://localhost:5000")
    app.run(debug=True, port=5000)
