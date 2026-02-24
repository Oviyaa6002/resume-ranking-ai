from flask import Flask, request, render_template
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        job_desc = request.form["job_description"]
        resumes = request.form.getlist("resumes")

        documents = [job_desc] + resumes
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(documents)

        scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

        results = list(enumerate(scores, start=1))
        results.sort(key=lambda x: x[1], reverse=True)

        return render_template("results.html", results=results)

    return render_template("index.html")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)