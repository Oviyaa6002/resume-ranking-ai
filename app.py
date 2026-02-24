from flask import Flask, render_template, request
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        job_desc = request.form["job_description"]
        resumes = request.form.getlist("resumes")

        # Remove empty resumes
        resumes = [r for r in resumes if r.strip() != ""]

        if not resumes:
            return render_template("index.html")

        # Combine job description and resumes
        documents = [job_desc] + resumes

        # TF-IDF Vectorization
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(documents)

        # Cosine Similarity
        scores = cosine_similarity(
            tfidf_matrix[0:1],
            tfidf_matrix[1:]
        ).flatten()

        # Convert to percentage & sort
        results = [
            (i + 1, round(score * 100, 2))
            for i, score in enumerate(scores)
        ]

        results.sort(key=lambda x: x[1], reverse=True)

        return render_template("results.html", results=results)

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)