from flask import Flask, request, render_template
import os
from PyPDF2 import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        job_desc = request.form["job_description"]
        resumes = request.form.getlist("resumes")
uploaded_files = request.files.getlist("pdf_resumes")

for file in uploaded_files:
    if file and file.filename.endswith(".pdf"):
        resumes.append(extract_text_from_pdf(file))

        documents = [job_desc] + resumes
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(documents)

        scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
        results = [(i+1, round(score * 100, 2)) for i, score in enumerate(scores)]
        results.sort(key=lambda x: x[1], reverse=True)
        results.sort(key=lambda x: x[1], reverse=True)

        return render_template("results.html", results=results)

    return render_template("index.html")

def extract_text_from_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)