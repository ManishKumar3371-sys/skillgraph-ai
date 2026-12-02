import re
from typing import Any, Dict, List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session
from app.models.models import Skill


def normalize_token(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9+.#/\s-]", " ", text.lower())).strip()


def extract_skills_from_text(text: str, db: Session) -> Dict[str, Any]:
    """
    Extract canonical skills from untrusted resume or job description text.
    Uses deterministic regex/alias matching + TF-IDF n-gram similarity for uncertain matches.
    """
    skills: List[Skill] = db.query(Skill).all()
    clean_text = normalize_token(text)
    matched: Dict[int, Dict[str, Any]] = {}

    for skill in skills:
        candidates = [skill.name] + (skill.aliases or [])
        best_conf = 0.0
        matched_term = None

        for term in candidates:
            norm_term = normalize_token(term)
            if not norm_term:
                continue
            pattern = r"(?<![a-z0-9])" + re.escape(norm_term) + r"(?![a-z0-9])"
            if re.search(pattern, clean_text):
                conf = 0.95 if term.lower() == skill.name.lower() else 0.88
                if conf > best_conf:
                    best_conf = conf
                    matched_term = term

        if best_conf > 0:
            matched[skill.id] = {
                "skill_id": skill.id,
                "skill_name": skill.name,
                "category": skill.category,
                "confidence": round(best_conf, 2),
                "matched_term": matched_term,
                "match_type": "exact" if best_conf >= 0.95 else "alias",
            }

    # Semantic/TF-IDF fallback on lines/phrases for skills not yet matched
    lines = [normalize_token(line) for line in text.splitlines() if len(line.strip()) > 3]
    if lines and len(matched) < len(skills):
        unmatched_skills = [s for s in skills if s.id not in matched]
        if unmatched_skills:
            skill_docs = [
                normalize_token(f"{s.name} {' '.join(s.aliases or [])} {s.description}")
                for s in unmatched_skills
            ]
            try:
                vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
                tfidf_matrix = vectorizer.fit_transform(skill_docs + [clean_text[:8000]])
                sims = cosine_similarity(tfidf_matrix[:-1], tfidf_matrix[-1:]).flatten()
                for idx, sim in enumerate(sims):
                    if sim >= 0.24:
                        s = unmatched_skills[idx]
                        matched[s.id] = {
                            "skill_id": s.id,
                            "skill_name": s.name,
                            "category": s.category,
                            "confidence": round(min(0.78, float(sim) + 0.35), 2),
                            "matched_term": "semantic-context",
                            "match_type": "semantic",
                        }
            except ValueError:
                pass

    results = sorted(matched.values(), key=lambda x: x["confidence"], reverse=True)
    return {
        "skills": results,
        "count": len(results),
    }


def resolve_skill_by_name(name: str, db: Session) -> Tuple[Skill | None, float]:
    """Resolve a user-entered skill name to a canonical Skill."""
    norm = normalize_token(name)
    skills: List[Skill] = db.query(Skill).all()
    for s in skills:
        if normalize_token(s.name) == norm:
            return s, 1.0
        for alias in s.aliases or []:
            if normalize_token(alias) == norm:
                return s, 0.92
    for s in skills:
        if norm in normalize_token(s.name) or normalize_token(s.name) in norm:
            return s, 0.8
    return None, 0.0
