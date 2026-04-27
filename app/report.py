"""
Report Generator
Outputs screening results as:
  - Pretty CLI table
  - JSON file
  - HTML report
"""

import json
import os
from datetime import datetime
from typing import List, Dict


# ─────────────────────────────────────────────
#  CLI TABLE
# ─────────────────────────────────────────────

def print_results_table(results: List[Dict], job_title: str = ""):
    """Print a formatted table to terminal."""
    print("\n" + "=" * 75)
    print(f"  🎯  SMART RESUME SCREENING RESULTS")
    if job_title:
        print(f"  📋  Position: {job_title}")
    print(f"  📅  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 75)

    if not results:
        print("  No candidates matched the criteria.\n")
        return

    header = f"{'Rank':<5} {'Candidate':<22} {'Score':>7} {'Grade':<18} {'Skill Match':>11} {'Exp':>5}"
    print(header)
    print("-" * 75)

    for r in results:
        rank = r.get("rank", "-")
        name = (r.get("name") or "Unknown")[:21]
        score = f"{r['score']:.1f}%"
        grade = r.get("grade", "")
        skill = f"{r['skill_match_pct']:.0f}%"
        exp = f"{r['experience_years']}yr" if r.get("experience_years") else "N/A"
        print(f"{rank:<5} {name:<22} {score:>7} {grade:<18} {skill:>11} {exp:>5}")

    print("-" * 75)
    print(f"  Total candidates evaluated: {len(results)}")
    print("=" * 75 + "\n")


def print_candidate_detail(result: Dict):
    """Print detailed breakdown for a single candidate."""
    print(f"\n{'─'*55}")
    print(f"  Candidate : {result.get('name', 'Unknown')}")
    print(f"  Email     : {result.get('email', 'N/A')}")
    print(f"  Score     : {result['score']}%  ({result.get('grade', '')})")
    print(f"  Rank      : #{result.get('rank', '?')}")
    print(f"\n  Score Breakdown:")
    bd = result.get("breakdown", {})
    print(f"    TF-IDF Similarity : {bd.get('tfidf', 0)*100:.1f}%")
    print(f"    Skill Match       : {bd.get('skills', 0)*100:.1f}%")
    print(f"    Experience        : {bd.get('experience', 0)*100:.1f}%")
    print(f"    Education         : {bd.get('education', 0)*100:.1f}%")
    matched = result.get("matched_skills", [])
    missing = result.get("missing_skills", [])
    if matched:
        print(f"\n  ✅ Matched Skills ({len(matched)}): {', '.join(matched)}")
    if missing:
        print(f"  ❌ Missing Skills ({len(missing)}): {', '.join(missing)}")
    print(f"{'─'*55}")


# ─────────────────────────────────────────────
#  JSON EXPORT
# ─────────────────────────────────────────────

def export_json(results: List[Dict], output_path: str = "output/results.json", job_title: str = ""):
    """Save results to JSON file."""
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
    payload = {
        "job_title": job_title,
        "generated_at": datetime.now().isoformat(),
        "total_candidates": len(results),
        "results": results,
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"  📄 JSON report saved → {output_path}")


# ─────────────────────────────────────────────
#  HTML REPORT
# ─────────────────────────────────────────────

def export_html(results: List[Dict], output_path: str = "output/report.html", job_title: str = ""):
    """Generate a styled HTML report."""
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)

    def badge_color(score):
        if score >= 85:
            return "#10b981"
        elif score >= 70:
            return "#3b82f6"
        elif score >= 50:
            return "#f59e0b"
        return "#ef4444"

    rows_html = ""
    for r in results:
        skills_html = ""
        for s in r.get("matched_skills", []):
            skills_html += f'<span class="skill matched">{s}</span> '
        for s in r.get("missing_skills", []):
            skills_html += f'<span class="skill missing">{s}</span> '

        color = badge_color(r["score"])
        rows_html += f"""
        <div class="card">
          <div class="card-header">
            <div class="rank">#{r.get('rank', '?')}</div>
            <div class="candidate-info">
              <h3>{r.get('name', 'Unknown')}</h3>
              <span class="email">{r.get('email') or 'N/A'}</span>
            </div>
            <div class="score-badge" style="background:{color}">
              {r['score']}%<br><small>{r.get('grade','')}</small>
            </div>
          </div>
          <div class="card-body">
            <div class="bars">
              <div class="bar-row"><span>TF-IDF</span>
                <div class="bar"><div class="fill" style="width:{r['breakdown']['tfidf']*100:.0f}%;background:#6366f1"></div></div>
                <b>{r['breakdown']['tfidf']*100:.0f}%</b></div>
              <div class="bar-row"><span>Skills</span>
                <div class="bar"><div class="fill" style="width:{r['skill_match_pct']:.0f}%;background:#10b981"></div></div>
                <b>{r['skill_match_pct']:.0f}%</b></div>
              <div class="bar-row"><span>Exp</span>
                <div class="bar"><div class="fill" style="width:{r['breakdown']['experience']*100:.0f}%;background:#f59e0b"></div></div>
                <b>{r.get('experience_years') or 'N/A'} yr</b></div>
            </div>
            <div class="skills-section">{skills_html}</div>
          </div>
        </div>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Resume Screening Report</title>
<style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{font-family:'Segoe UI',system-ui,sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh;padding:2rem}}
  h1{{font-size:2rem;color:#f8fafc;margin-bottom:.25rem}}
  .subtitle{{color:#94a3b8;margin-bottom:2rem}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(480px,1fr));gap:1.5rem}}
  .card{{background:#1e293b;border:1px solid #334155;border-radius:12px;overflow:hidden}}
  .card-header{{display:flex;align-items:center;gap:1rem;padding:1.25rem;background:#162032}}
  .rank{{font-size:1.5rem;font-weight:700;color:#64748b;min-width:2rem}}
  .candidate-info h3{{font-size:1.1rem;color:#f1f5f9}}
  .email{{font-size:.8rem;color:#64748b}}
  .score-badge{{margin-left:auto;background:#10b981;color:#fff;border-radius:8px;padding:.5rem .75rem;text-align:center;font-weight:700;font-size:1.1rem;line-height:1.3;min-width:80px}}
  .score-badge small{{font-size:.65rem;font-weight:400;display:block}}
  .card-body{{padding:1.25rem}}
  .bars{{margin-bottom:1rem}}
  .bar-row{{display:flex;align-items:center;gap:.5rem;margin-bottom:.4rem;font-size:.82rem}}
  .bar-row span{{min-width:50px;color:#94a3b8}}
  .bar{{flex:1;background:#334155;border-radius:4px;height:8px;overflow:hidden}}
  .fill{{height:100%;border-radius:4px;transition:width .6s ease}}
  .bar-row b{{min-width:45px;text-align:right;font-size:.8rem;color:#cbd5e1}}
  .skill{{display:inline-block;padding:.2rem .5rem;border-radius:4px;font-size:.72rem;margin:.15rem .1rem}}
  .matched{{background:#064e3b;color:#34d399;border:1px solid #10b981}}
  .missing{{background:#450a0a;color:#f87171;border:1px solid #ef4444}}
  .header-bar{{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:2rem;flex-wrap:wrap;gap:1rem}}
  .meta{{background:#1e293b;border:1px solid #334155;border-radius:8px;padding:.75rem 1.25rem;font-size:.85rem;color:#94a3b8}}
</style>
</head>
<body>
<div class="header-bar">
  <div>
    <h1>🎯 Resume Screening Report</h1>
    <p class="subtitle">Position: {job_title or 'General'} &nbsp;·&nbsp; {len(results)} Candidates Evaluated</p>
  </div>
  <div class="meta">Generated: {datetime.now().strftime('%B %d, %Y %H:%M')}</div>
</div>
<div class="grid">{rows_html}</div>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  🌐 HTML report saved → {output_path}")
