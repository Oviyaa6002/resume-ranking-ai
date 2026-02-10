from flask import Flask, render_template, request
import os

from nlp.preprocess import preprocess
from nlp.similarity import rank_resumes
from nlp.file_reader import read_resume

app = Flask(__name__)

UPLOAD_FOLDER = "data/resumes"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/rank", methods=["POST"])
def rank():
    job_description = request.form["job_description"]
    uploaded_files = request.files.getlist("resumes")

    resumes = []
    resume_names = []

    for file in uploaded_files:
        save_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(save_path)

        text = read_resume(save_path)
        resumes.append(preprocess(text))
        resume_names.append(file.filename)

    ranked = rank_resumes(job_description, resumes, resume_names)

    return render_template("result.html", ranked=ranked)

if __name__ == "__main__":
    if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)


import matplotlib.pyplot as plt

def plot_scores(ranked):
    names = [r[0] for r in ranked]
    scores = [r[1] for r in ranked]

    plt.figure(figsize=(8,5))
    plt.barh(names, scores)
    plt.xlabel("Match Score")
    plt.title("Resume Matching Scores")
    plt.tight_layout()
    plt.show()
plot_scores(ranked)
