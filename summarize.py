# from transformers import pipeline

# # Load the summarization pipeline
# summarizer = pipeline("summarization", model="t5-small", tokenizer="t5-small")

# # Your input text
# text = """
# Artificial Intelligence (AI) is the simulation of human intelligence processes by machines, especially computer systems.
# These processes include learning, reasoning, and self-correction. AI is being used across various industries to automate tasks,
# analyze large datasets, and improve efficiency. From self-driving cars to virtual assistants, AI continues to transform how we live and work.
# """

# # Run summarization
# summary = summarizer(text, max_length=60, min_length=20, do_sample=False)

# # Print result
# print("Summary:")
# print(summary[0]['summary_text'])
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lex_rank import LexRankSummarizer
import os
import fitz  # PyMuPDF
from PIL import Image
import pytesseract

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def summarize_text(text, sentence_count=3):
    parser = PlaintextParser.from_string(text, Tokenizer("english"))
    summarizer = LexRankSummarizer()
    summary = summarizer(parser.document, sentence_count)
    return " ".join(str(sentence) for sentence in summary)

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def extract_text_from_image(image_path):
    image = Image.open(image_path)
    return pytesseract.image_to_string(image)

@app.route('/')
def index():
    return render_template('upload.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    summary = None

    if request.method == 'POST':
        file = request.files['file']
        if file:
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)

            ext = filename.lower().split('.')[-1]
            if ext == 'pdf':
                extracted_text = extract_text_from_pdf(file_path)
            elif ext in ['png', 'jpg', 'jpeg']:
                extracted_text = extract_text_from_image(file_path)
            else:
                extracted_text = ""

            if extracted_text.strip():
                summary = summarize_text(extracted_text)
            else:
                summary = "Could not extract any readable text from the uploaded file."

    return render_template('upload.html', summary=summary)

@app.route('/about')
def about():
    return render_template('about.html')
