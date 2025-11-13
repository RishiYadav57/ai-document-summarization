from flask import Flask, request, render_template, jsonify
import os
import re
import heapq
from werkzeug.utils import secure_filename
import fitz  
import pytesseract
from PIL import Image


pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


app = Flask(__name__)
app_root = os.path.dirname(os.path.abspath(__file__))
upload_folder = os.path.join(app_root, 'uploads')
app.config['UPLOAD_FOLDER'] = upload_folder
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 


os.makedirs(upload_folder, exist_ok=True)



@app.route('/')
def index():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    summary = ""

    if request.method == 'POST':
        uploaded_file = request.files.get('file')
        if not uploaded_file or uploaded_file.filename == '':
            return render_template('upload.html', summary="No file selected.")

        filename = secure_filename(uploaded_file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        uploaded_file.save(file_path)

        
        if filename.lower().endswith('.pdf'):
            text = extract_text_from_pdf(file_path)
        elif filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            text = extract_text_from_image(file_path)
        else:
            return render_template('upload.html', summary="Unsupported file format.")

        summary = summarize_text(text)

    return render_template('upload.html', summary=summary)

@app.route('/summarize-legal', methods=['POST'])
def summarize_legal():
    data = request.get_json()
    text = data.get('legal_text', '')
    summary = summarize_text(text)
    return jsonify({'summary': summary})




def extract_text_from_pdf(pdf_path):
    try:
        text = ""
        with fitz.open(pdf_path) as doc:
            for page in doc:
                text += page.get_text()
        return text.strip()
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

def extract_text_from_image(image_path):
    try:
        image = Image.open(image_path)
        return pytesseract.image_to_string(image).strip()
    except Exception as e:
        return f"Error reading image: {str(e)}"

def summarize_text(text, num_sentences=8):
    text = re.sub(r'\s+', ' ', text)
    sentences = re.split(r'(?<=[.!?]) +', text)

    stopwords = set([
        'the', 'and', 'is', 'in', 'to', 'of', 'that', 'for', 'on', 'with',
        'as', 'by', 'an', 'be', 'are', 'this', 'it', 'from', 'or', 'at'
    ])

    word_frequencies = {}
    for word in re.findall(r'\w+', text.lower()):
        if word not in stopwords and len(word) > 2:
            word_frequencies[word] = word_frequencies.get(word, 0) + 1

    max_freq = max(word_frequencies.values(), default=1)
    for word in word_frequencies:
        word_frequencies[word] /= max_freq

    sentence_scores = {}
    for sentence in sentences:
        score = 0
        word_count = 0
        for word in re.findall(r'\w+', sentence.lower()):
            if word in word_frequencies:
                score += word_frequencies[word]
                word_count += 1
        if word_count > 0:
            sentence_scores[sentence] = score / word_count

    best_sentences = heapq.nlargest(num_sentences, sentence_scores, key=sentence_scores.get)
    summary = ' '.join(best_sentences)
    return summary if summary else "Could not generate summary."
    


if __name__ == '__main__':
    app.run(debug=True)





