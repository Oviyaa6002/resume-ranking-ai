from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ⭐ IMPORTANT SKILLS LIST
IMPORTANT_SKILLS = {
    "python": 2.0,
    "machine learning": 2.5,
    "data science": 2.2,
    "sql": 1.8,
    "deep learning": 2.5,
    "flask": 1.7
}

def boost_score(resume_text, score):
    boost = 0
    for skill in IMPORTANT_SKILLS:
        if skill in resume_text:
            boost += 0.05   # weight per skill
    return score + boost

def rank_resumes(job_desc, resumes, resume_names):
  documents = [apply_skill_weighting(job_desc)] + [
    apply_skill_weighting(r) for r in resumes]
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(documents)

    scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:])[0]

    ranked = []
    for name, resume_text, score in zip(resume_names, resumes, scores):
        final_score = boost_score(resume_text.lower(), score)
        ranked.append((name, final_score))

    ranked = sorted(ranked, key=lambda x: x[1], reverse=True)
    return ranked

def apply_skill_weighting(text):
    text = text.lower()
    for skill, weight in IMPORTANT_SKILLS.items():
        if skill in text:
            text += (" " + skill) * int(weight * 3)
    return text


