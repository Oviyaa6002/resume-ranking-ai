from flask import Flask, render_template_string, request, jsonify
import os
import re
from werkzeug.utils import secure_filename
from docx import Document

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ATS_KEYWORDS = {
    "python": 15, "java": 14, "javascript": 12, "sql": 13,
    "machine learning": 16, "deep learning": 15, "data science": 15,
    "tensorflow": 14, "pytorch": 14, "nlp": 14, "cv": 13,
    "flask": 11, "django": 11, "fastapi": 11, "react": 12, "angular": 11, "vue": 11,
    "rest api": 10, "graphql": 10, "docker": 12, "kubernetes": 12,
    "aws": 12, "gcp": 11, "azure": 11, "git": 10, "github": 10,
    "agile": 8, "scrum": 8, "leadership": 9, "communication": 8,
    "html": 10, "css": 10, "bootstrap": 9, "tailwind": 9,
    "postgresql": 11, "mongodb": 10, "redis": 10, "mysql": 10,
    "ci/cd": 11, "jenkins": 10, "gitlab": 10, "aws s3": 11,
    "numpy": 10, "pandas": 10, "scikit-learn": 10, "keras": 10,
}

def extract_text_from_docx(filepath):
    """Extract text from DOCX properly"""
    try:
        doc = Document(filepath)
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += cell.text + "\n"
        return text if len(text) > 50 else ""
    except Exception as e:
        print(f"DOCX Error: {e}")
        return ""

def extract_text_from_pdf_simple(filepath):
    """Extract text from PDF - simple but effective method"""
    try:
        with open(filepath, 'rb') as f:
            content = f.read()
            # Try UTF-8 first, then latin-1
            try:
                text = content.decode('utf-8', errors='ignore')
            except:
                text = content.decode('latin-1', errors='ignore')
            
            # Remove excessive special characters but keep spaces
            text = re.sub(r'[^\w\s@.,-]', ' ', text)
            text = re.sub(r'\s+', ' ', text)
            
        print(f"PDF extracted length: {len(text)}")
        return text if len(text) > 100 else ""
    except Exception as e:
        print(f"PDF Error: {e}")
        return ""

def extract_resume_text(filepath):
    """Extract text from resume file"""
    filename = filepath.lower()
    if filename.endswith('.docx') or filename.endswith('.doc'):
        text = extract_text_from_docx(filepath)
    elif filename.endswith('.pdf'):
        text = extract_text_from_pdf_simple(filepath)
    else:
        text = ""
    
    print(f"Extracted text length for {os.path.basename(filepath)}: {len(text)}")
    return text

def calculate_similarity(text1, text2):
    """Calculate text similarity"""
    words1 = set(w.lower() for w in text1.split() if len(w) > 3)
    words2 = set(w.lower() for w in text2.split() if len(w) > 3)
    
    if not words1 or not words2:
        return 0
    
    intersection = len(words1 & words2)
    union = len(words1 | words2)
    
    similarity = (intersection / union) * 100 if union > 0 else 0
    return round(similarity, 2)

def get_keywords_from_text(text):
    """Extract all keywords from text"""
    text_lower = text.lower()
    found = []
    for keyword in ATS_KEYWORDS.keys():
        if keyword in text_lower:
            found.append(keyword)
    return found

def analyze_job_description(job_desc):
    """Analyze job description and extract requirements"""
    lines = job_desc.split('\n')
    requirements = []
    
    for line in lines:
        line = line.strip()
        if line and (
            line.startswith(('-', '*', '•', '→', '✓', '·')) or
            'must' in line.lower() or
            'required' in line.lower() or
            'should' in line.lower() or
            'skills' in line.lower() or
            'experience' in line.lower()
        ):
            requirements.append(line)
    
    keywords = get_keywords_from_text(job_desc)
    return {
        'keywords': keywords,
        'requirements': requirements[:10]  # Top 10 requirements
    }

def calculate_ats_score(resume_text, job_description):
    """Calculate ATS score"""
    resume_lower = resume_text.lower()
    job_lower = job_description.lower()
    
    matched_keywords = []
    missing_keywords = []
    
    job_keywords = set()
    for keyword in ATS_KEYWORDS.keys():
        if keyword in job_lower:
            job_keywords.add(keyword)
    
    for keyword in job_keywords:
        if keyword in resume_lower:
            matched_keywords.append(keyword)
        else:
            missing_keywords.append(keyword)
    
    if job_keywords:
        match_percent = (len(matched_keywords) / len(job_keywords)) * 100
    else:
        match_percent = 50  # Default if no keywords found
    
    return {
        'ats_score': round(match_percent, 2),
        'matched': sorted(matched_keywords),
        'missing': sorted(missing_keywords),
        'total_required': len(job_keywords),
        'total_matched': len(matched_keywords)
    }

def extract_contact_info(text):
    """Extract email and phone"""
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}'
    
    email = re.search(email_pattern, text)
    phone = re.search(phone_pattern, text)
    
    return {
        'email': email.group(0) if email else 'Not provided',
        'phone': phone.group(0) if phone else 'Not provided'
    }

def extract_name(text):
    """Extract candidate name"""
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    for line in lines[:10]:
        words = line.split()
        if 2 <= len(words) <= 4 and '@' not in line and line[0].isupper():
            return line[:50]
    return "Candidate"

def generate_improvement_suggestions(resume_text, job_description, ats_data):
    """Generate specific improvement suggestions"""
    suggestions = []
    
    missing = ats_data['missing']
    if missing:
        suggestions.append({
            'type': 'skills',
            'title': 'Add Missing Technical Skills',
            'items': missing[:5],
            'description': f'The job description mentions these {len(missing)} important skills that are not in your resume.'
        })
    
    # Check for resume sections
    has_experience = 'experience' in resume_text.lower() or 'work' in resume_text.lower()
    has_education = 'education' in resume_text.lower() or 'degree' in resume_text.lower()
    has_projects = 'project' in resume_text.lower()
    has_skills = 'skill' in resume_text.lower()
    
    if not has_experience:
        suggestions.append({
            'type': 'section',
            'title': 'Add Professional Experience Section',
            'description': 'Include a "Professional Experience" or "Work Experience" section with job titles, companies, dates, and key responsibilities.'
        })
    
    if not has_education:
        suggestions.append({
            'type': 'section',
            'title': 'Add Education Section',
            'description': 'Include your educational background with degree, institution, graduation date, and relevant coursework.'
        })
    
    if not has_skills:
        suggestions.append({
            'type': 'section',
            'title': 'Add Skills Section',
            'description': f'Create a dedicated "Skills" section listing {len(ats_data["matched"])} matched skills and others.'
        })
    
    if not has_projects:
        suggestions.append({
            'type': 'section',
            'title': 'Add Projects Section',
            'description': 'Showcase 2-3 relevant projects with descriptions that align with the job requirements.'
        })
    
    # Check resume length
    if len(resume_text) < 500:
        suggestions.append({
            'type': 'length',
            'title': 'Expand Resume Content',
            'description': 'Your resume appears short. Add more details about your experience, achievements, and responsibilities.'
        })
    
    return suggestions

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/rank', methods=['POST'])
def rank_resumes():
    try:
        job_desc = request.form.get('job_desc', '').strip()
        files = request.files.getlist('resumes')
        
        if not files or not job_desc:
            return jsonify({'error': 'Please provide job description and resumes'}), 400
        
        if len(job_desc) < 50:
            return jsonify({'error': 'Job description is too short. Please provide more details.'}), 400
        
        results = []
        job_analysis = analyze_job_description(job_desc)
        
        for file in files:
            if file and file.filename:
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                print(f"\nProcessing: {filename}")
                resume_text = extract_resume_text(filepath)
                
                if not resume_text or len(resume_text) < 100:
                    print(f"Skipping {filename} - insufficient text extracted")
                    try:
                        os.remove(filepath)
                    except:
                        pass
                    continue
                
                ats_data = calculate_ats_score(resume_text, job_desc)
                similarity = calculate_similarity(resume_text, job_desc)
                contact = extract_contact_info(resume_text)
                name = extract_name(resume_text)
                suggestions = generate_improvement_suggestions(resume_text, job_desc, ats_data)
                
                combined_score = (ats_data['ats_score'] * 0.6 + similarity * 0.4)
                
                results.append({
                    'name': name,
                    'file': filename,
                    'ats_score': ats_data['ats_score'],
                    'similarity_score': similarity,
                    'combined_score': round(combined_score, 2),
                    'matched_skills': ats_data['matched'],
                    'missing_skills': ats_data['missing'],
                    'email': contact['email'],
                    'phone': contact['phone'],
                    'suggestions': suggestions,
                    'total_matched': ats_data['total_matched'],
                    'total_required': ats_data['total_required'],
                    'resume_length': len(resume_text)
                })
                
                try:
                    os.remove(filepath)
                except:
                    pass
        
        if not results:
            return jsonify({'error': 'Could not extract text from any resume files. Please check file formats.'}), 400
        
        results.sort(key=lambda x: x['combined_score'], reverse=True)
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results),
            'job_analysis': job_analysis
        })
    
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': f'Error: {str(e)}'}), 500

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Resume Ranking System</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
<style>
:root {
  --primary: #6366f1;
  --secondary: #8b5cf6;
  --success: #10b981;
  --danger: #ef4444;
  --warning: #f59e0b;
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
}
.navbar {
  background: rgba(255,255,255,.1);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255,255,255,.2);
}
.navbar-brand {
  font-weight: 700;
  font-size: 1.5rem;
  color: #fff !important;
}
.hero {
  padding: 60px 20px;
  color: #fff;
  text-align: center;
}
.hero h1 {
  font-size: 2.5rem;
  font-weight: 800;
  margin-bottom: 20px;
}
.hero p {
  font-size: 1.1rem;
  opacity: .95;
}
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 20px;
}
.card-glass {
  background: rgba(255,255,255,.95);
  border-radius: 20px;
  border: 1px solid rgba(255,255,255,.2);
  box-shadow: 0 8px 32px rgba(0,0,0,.1);
  padding: 40px;
}
.form-label {
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 10px;
}
textarea.form-control {
  border-radius: 10px;
  border: 2px solid #e5e7eb;
  min-height: 120px;
}
textarea.form-control:focus {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, .1);
}
.drop-zone {
  border: 3px dashed #cbd5e1;
  border-radius: 15px;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  transition: all .3s ease;
}
.drop-zone:hover,
.drop-zone.dragover {
  border-color: var(--primary);
  background: linear-gradient(135deg, rgba(99, 102, 241, .1), rgba(139, 92, 246, .1));
}
.drop-zone i {
  font-size: 3rem;
  color: var(--primary);
  margin-bottom: 15px;
}
.drop-zone-text {
  color: #1f2937;
  font-weight: 600;
  margin: 10px 0;
}
.file-item {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  padding: 12px 15px;
  margin-bottom: 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.btn-submit {
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  border: none;
  border-radius: 10px;
  padding: 14px 40px;
  font-weight: 600;
  font-size: 1rem;
  color: #fff;
  cursor: pointer;
  transition: all .3s ease;
  width: 100%;
}
.btn-submit:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(99, 102, 241, .3);
  color: #fff;
}
.loading {
  display: none;
  text-align: center;
}
.spinner {
  border: 4px solid #f3f4f6;
  border-top: 4px solid var(--primary);
  border-radius: 50%;
  width: 40px;
  height: 40px;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}
@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}
.results {
  display: none;
  margin-top: 40px;
}
.result-card {
  background: #fff;
  border-radius: 15px;
  padding: 30px;
  margin-bottom: 30px;
  border-left: 5px solid var(--primary);
  box-shadow: 0 4px 15px rgba(0,0,0,.08);
}
.rank-badge {
  display: inline-block;
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  color: #fff;
  padding: 8px 15px;
  border-radius: 50px;
  font-weight: 700;
  font-size: 0.9rem;
}
.candidate-name {
  font-size: 1.3rem;
  font-weight: 700;
  color: #1f2937;
  margin: 15px 0 5px;
}
.score-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 15px;
  margin: 20px 0;
}
.score-box {
  background: linear-gradient(135deg, rgba(99, 102, 241, .1), rgba(139, 92, 246, .1));
  border-radius: 10px;
  padding: 15px;
  text-align: center;
}
.score-label {
  font-size: .85rem;
  color: #6b7280;
  font-weight: 600;
  margin-bottom: 5px;
}
.score-value {
  font-size: 2rem;
  font-weight: 800;
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.skills-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin: 20px 0;
}
.skills-section h5 {
  font-weight: 700;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.badge {
  display: inline-block;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: .85rem;
  font-weight: 600;
  margin: 4px 4px 4px 0;
}
.badge-success {
  background: rgba(16, 185, 129, .2);
  color: var(--success);
}
.badge-danger {
  background: rgba(239, 68, 68, .2);
  color: var(--danger);
}
.suggestions-section {
  background: linear-gradient(135deg, rgba(245, 158, 11, .05), rgba(139, 92, 246, .05));
  border-left: 4px solid var(--warning);
  border-radius: 10px;
  padding: 20px;
  margin-top: 20px;
}
.suggestions-section h5 {
  color: var(--warning);
  font-weight: 700;
  margin-bottom: 15px;
}
.suggestion-item {
  background: white;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 12px;
  border-left: 3px solid var(--warning);
}
.suggestion-item .suggestion-title {
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 5px;
}
.suggestion-item .suggestion-desc {
  font-size: 0.9rem;
  color: #6b7280;
  margin-bottom: 8px;
}
.suggestion-items {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.suggestion-keyword {
  background: var(--danger);
  color: white;
  padding: 4px 10px;
  border-radius: 15px;
  font-size: 0.85rem;
  font-weight: 600;
}
.match-percentage {
  display: inline-block;
  margin-left: 10px;
  padding: 4px 12px;
  background: var(--success);
  color: white;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
}
@media (max-width: 768px) {
  .hero h1 { font-size: 1.8rem; }
  .card-glass { padding: 25px; }
  .skills-container { grid-template-columns: 1fr; }
  .score-container { grid-template-columns: 1fr; }
}
</style>
</head>
<body>
<nav class="navbar navbar-expand-lg">
<div class="container-fluid">
<span class="navbar-brand"><i class="fas fa-brain"></i> Resume Ranker AI</span>
<span style="color:#fff;opacity:.8">ATS-Powered System</span>
</div>
</nav>

<div class="hero">
<h1>Resume Ranking System</h1>
<p>AI-Powered ATS for Smart Candidate Screening & Resume Improvement</p>
</div>

<div class="container">
<div class="card-glass">
<form id="rankForm">
<div class="mb-4">
<label class="form-label"><i class="fas fa-briefcase"></i> Job Description</label>
<textarea class="form-control" id="jobDesc" name="job_desc" placeholder="Paste complete job description here..." required></textarea>
</div>

<div class="mb-4">
<label class="form-label"><i class="fas fa-file-upload"></i> Upload Resumes</label>
<div class="drop-zone" id="dropZone">
<i class="fas fa-cloud-upload-alt"></i>
<div class="drop-zone-text">Drag & Drop Resumes Here</div>
<div style="color:#6b7280;font-size:.9rem">or click to browse (PDF, DOCX)</div>
</div>
<div id="fileList" class="mt-3"></div>
</div>

<input type="file" id="fileInput" name="resumes" multiple accept=".docx,.pdf,.doc" hidden>

<button type="submit" class="btn-submit"><i class="fas fa-magic"></i> Analyze & Rank Resumes</button>
</form>

<div class="loading" id="loadingDiv">
<div class="spinner"></div>
<p>Analyzing resumes and generating suggestions...</p>
</div>

<div class="results" id="resultsDiv">
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:30px">
<h3><i class="fas fa-chart-bar"></i> Resume Analysis Results</h3>
<button class="btn btn-outline-primary btn-sm" type="button" onclick="location.reload()"><i class="fas fa-redo"></i> New Analysis</button>
</div>
<div id="resultsList"></div>
</div>
</div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>

<script>
const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const fileList = document.getElementById('fileList');
const form = document.getElementById('rankForm');
const loadingDiv = document.getElementById('loadingDiv');
const resultsDiv = document.getElementById('resultsDiv');
let selectedFiles = [];

dropZone.addEventListener('click', () => fileInput.click());

['dragenter', 'dragover'].forEach(evt => {
  dropZone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
  });
});

['dragleave', 'drop'].forEach(evt => {
  dropZone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
  });
});

dropZone.addEventListener('drop', (e) => addFiles(e.dataTransfer.files));
fileInput.addEventListener('change', () => addFiles(fileInput.files));

function addFiles(newFiles) {
  for (let f of newFiles) {
    if (!selectedFiles.some(sf => sf.name === f.name)) {
      selectedFiles.push(f);
    }
  }
  renderFiles();
  syncInput();
}

function renderFiles() {
  fileList.innerHTML = '';
  selectedFiles.forEach((f, idx) => {
    const item = document.createElement('div');
    item.className = 'file-item';
    item.innerHTML = `<span><i class="fas fa-file-pdf"></i> ${f.name}</span><button type="button" class="btn btn-sm btn-outline-danger" onclick="removeFile(${idx})"><i class="fas fa-trash"></i></button>`;
    fileList.appendChild(item);
  });
}

function removeFile(idx) {
  selectedFiles.splice(idx, 1);
  renderFiles();
  syncInput();
}

function syncInput() {
  const dt = new DataTransfer();
  selectedFiles.forEach(f => dt.items.add(f));
  fileInput.files = dt.files;
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  
  if (selectedFiles.length === 0) {
    alert('Please upload at least one resume');
    return;
  }
  
  loadingDiv.style.display = 'block';
  resultsDiv.style.display = 'none';
  
  const formData = new FormData();
  formData.append('job_desc', document.getElementById('jobDesc').value);
  selectedFiles.forEach(f => formData.append('resumes', f));
  
  try {
    const response = await fetch('/api/rank', {
      method: 'POST',
      body: formData
    });
    
    const data = await response.json();
    
    if (data.success) {
      displayResults(data.results);
    } else {
      alert('Error: ' + data.error);
    }
  } catch (error) {
    alert('Error: ' + error);
  } finally {
    loadingDiv.style.display = 'none';
  }
});

function displayResults(results) {
  const resultsList = document.getElementById('resultsList');
  resultsList.innerHTML = '';
  
  results.forEach((r, idx) => {
    const card = document.createElement('div');
    card.className = 'result-card';
    
    const skillsHtml = `<div class="skills-container">
      <div class="skills-section">
        <h5 style="color:var(--success)"><i class="fas fa-check-circle"></i> Matched (${r.matched_skills.length}/${r.total_required})</h5>
        ${r.matched_skills.length > 0 ? r.matched_skills.map(s => `<span class="badge badge-success">${s}</span>`).join('') : '<span class="text-muted">None yet</span>'}
      </div>
      <div class="skills-section">
        <h5 style="color:var(--danger)"><i class="fas fa-times-circle"></i> Missing (${r.missing_skills.length})</h5>
        ${r.missing_skills.length > 0 ? r.missing_skills.map(s => `<span class="badge badge-danger">${s}</span>`).join('') : '<span class="text-success">Perfect Match!</span>'}
      </div>
    </div>`;
    
    const suggestionsHtml = r.suggestions.length > 0 ? `<div class="suggestions-section">
      <h5><i class="fas fa-lightbulb"></i> How to Improve Your Resume</h5>
      ${r.suggestions.map(s => `
        <div class="suggestion-item">
          <div class="suggestion-title"><i class="fas fa-arrow-right"></i> ${s.title}</div>
          <div class="suggestion-desc">${s.description}</div>
          ${s.items ? `<div class="suggestion-items">${s.items.slice(0, 5).map(item => `<span class="suggestion-keyword">${item}</span>`).join('')}</div>` : ''}
        </div>
      `).join('')}
    </div>` : '';
    
    card.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:start;margin-bottom:15px">
        <div>
          <span class="rank-badge">#${idx+1} ${r.name}</span>
          <div style="font-size:0.9rem;color:#6b7280;margin-top:8px">
            <i class="fas fa-envelope"></i> ${r.email}
          </div>
        </div>
        <div style="text-align:right">
          <div style="font-size:2.8rem;font-weight:800;background:linear-gradient(135deg,#6366f1,#8b5cf6);-webkit-background-clip:text;-webkit-text-fill-color:transparent">${r.combined_score}%</div>
          <small style="color:#6b7280">Overall Match</small>
        </div>
      </div>
      <div class="score-container">
        <div class="score-box">
          <div class="score-label">ATS Score</div>
          <div class="score-value">${r.ats_score}%</div>
          <small style="color:#6b7280">${r.total_matched}/${r.total_required} keywords</small>
        </div>
        <div class="score-box">
          <div class="score-label">Similarity</div>
          <div class="score-value">${r.similarity_score}%</div>
          <small style="color:#6b7280">Content match</small>
        </div>
        <div class="score-box">
          <div class="score-label">Combined</div>
          <div class="score-value">${r.combined_score}%</div>
          <small style="color:#6b7280">Final score</small>
        </div>
      </div>
      ${skillsHtml}
      ${suggestionsHtml}
    `;
    
    resultsList.appendChild(card);
  });
  
  resultsDiv.style.display = 'block';
  resultsDiv.scrollIntoView({ behavior: 'smooth' });
}
</script>

</body>
</html>"""

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  Resume Ranking System - Complete Version")
    print("="*60)
    print("\n  Open browser: http://127.0.0.1:5000")
    print("\n  Features:")
    print("  - Upload & Extract Resumes (PDF, DOCX)")
    print("  - ATS-Based Ranking")
    print("  - Skill Gap Analysis")
    print("  - Resume Improvement Suggestions")
    print("\n  Press Ctrl+C to stop\n")
    print("="*60 + "\n")
    app.run(debug=False, host='127.0.0.1', port=5000, threaded=True)
