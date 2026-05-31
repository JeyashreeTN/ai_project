from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from gtts import gTTS
# from moviepy.editor import *
from moviepy import TextClip, concatenate_videoclips, AudioFileClip
from gtts import gTTS
from googletrans import Translator
import uuid
import uuid
import os

# Text extraction libraries
from PyPDF2 import PdfReader
import docx
from pptx import Presentation

from transformers import pipeline
import random
from nltk.corpus import wordnet

# NLP summarization
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer
from sumy.nlp.stemmers import Stemmer
from sumy.utils import get_stop_words
import nltk
# nltk.download('punkt_tab')
# nltk.download('wordnet')
# nltk.download('punkt')
# nltk.download('stopwords')
from rake_nltk import Rake
from nltk.corpus import wordnet
# nltk.download('wordnet')
# nltk.download('omw-1.4')

# --- App setup ---
app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Paths
basedir = os.path.abspath(os.path.dirname(__file__))
# UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)


UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['EXTRACT_FOLDER'] = os.path.join(basedir, 'extracted_images') 



# Config
# app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False




db = SQLAlchemy(app)

# --- User Model ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# --- Auth Routes ---
@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        if User.query.filter_by(username=username).first():
            flash("Username already exists!")
            return redirect(url_for('register'))

        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash("Registered successfully! Please log in.")
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials.")
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session['username'])

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for('login'))

# --- Summarization Feature ---

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'pptx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(path):
    text = ""
    reader = PdfReader(path)
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def extract_text_from_docx(path):
    doc = docx.Document(path)
    return "\n".join([para.text for para in doc.paragraphs if para.text.strip() != ""])

def extract_text_from_pptx(path):
    prs = Presentation(path)
    text_runs = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text_runs.append(shape.text)
    return "\n".join(text_runs)

def summarize_text(text, num_sentences=3, language="english"):
    parser = PlaintextParser.from_string(text, Tokenizer(language))
    stemmer = Stemmer(language)
    summarizer = LsaSummarizer(stemmer)
    summarizer.stop_words = get_stop_words(language)
    summary = summarizer(parser.document, num_sentences)
    return " ".join(str(sentence) for sentence in summary)

# @app.route('/summarization', methods=['GET', 'POST'])
# def summarization():
#     if 'user_id' not in session:
#         return redirect(url_for('login'))

#     if request.method == 'POST':
#         file = request.files.get('file')
#         if not file or file.filename == '':
#             flash("Please upload a valid file.")
#             return redirect(request.url)

#         if not allowed_file(file.filename):
#             flash("Only PDF, DOCX, and PPTX files are supported.")
#             return redirect(request.url)

#         filename = secure_filename(file.filename)
#         filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
#         file.save(filepath)

#         ext = filename.rsplit('.', 1)[1].lower()

#         if ext == 'pdf':
#             extracted_text = extract_text_from_pdf(filepath)
#         elif ext == 'docx':
#             extracted_text = extract_text_from_docx(filepath)
#         elif ext == 'pptx':
#             extracted_text = extract_text_from_pptx(filepath)
#         else:
#             extracted_text = ""

#         if not extracted_text.strip():
#             flash("Failed to extract text from the file.")
#             return redirect(request.url)

#         summary = summarize_text(extracted_text, num_sentences=3)

#         return render_template("summarization_result.html",
#                                summary=summary,
#                                original_text=extracted_text[:5000],
#                                filename=filename)

#     return render_template("summarization.html", username=session['username'])


from gtts import gTTS
import uuid

@app.route('/summarization', methods=['GET', 'POST'])
def summarization():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        file = request.files.get('file')
        if not file or file.filename == '':
            flash("Please upload a valid file.")
            return redirect(request.url)

        if not allowed_file(file.filename):
            flash("Only PDF, DOCX, and PPTX files are supported.")
            return redirect(request.url)

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        ext = filename.rsplit('.', 1)[1].lower()

        if ext == 'pdf':
            extracted_text = extract_text_from_pdf(filepath)
        elif ext == 'docx':
            extracted_text = extract_text_from_docx(filepath)
        elif ext == 'pptx':
            extracted_text = extract_text_from_pptx(filepath)
        else:
            extracted_text = ""

        if not extracted_text.strip():
            flash("Failed to extract text from the file.")
            return redirect(request.url)

        # Get language from form (default 'en')
        lang = request.form.get('language', 'en')

        # Summarize text
        summary = summarize_text(extracted_text, num_sentences=3, language=lang)

        # Generate TTS audio for the summary
        tts = gTTS(text=summary, lang=lang)
        audio_filename = f"{uuid.uuid4()}.mp3"
        audio_path = os.path.join(app.config['UPLOAD_FOLDER'], audio_filename)
        tts.save(audio_path)

        return render_template("summarization_result.html",
                               summary=summary,
                               original_text=extracted_text[:5000],
                               filename=filename,
                               audio_file=audio_filename)

    return render_template("summarization.html", username=session['username'])



# ##

# @app.route('/summary_audio', methods=['POST'])
# def summary_audio():
#     if 'user_id' not in session:
#         return redirect(url_for('login'))

#     summary_text = request.form.get('summary_text')
#     language = request.form.get('language', 'en')

#     if not summary_text:
#         flash("No summary text found to convert to audio.")
#         return redirect(url_for('summarization'))

#     try:
#         tts = gTTS(text=summary_text, lang=language)
#         audio_filename = f"{uuid.uuid4()}.mp3"
#         audio_path = os.path.join(app.config['UPLOAD_FOLDER'], audio_filename)
#         tts.save(audio_path)

#         # Render summarization_result.html again but now with audio file info
#         return render_template("summarization_result.html",
#                                summary=summary_text,
#                                audio_file=audio_filename,
#                                original_text="",
#                                filename="Summary Audio")

#     except Exception as e:
#         flash(f"Failed to generate audio: {e}")
#         return redirect(url_for('summarization'))
@app.route('/summary_audio', methods=['POST'])
def summary_audio():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    summary_text = request.form.get('summary_text')
    language = request.form.get('language', 'en')

    if not summary_text or not language:
        flash("Summary text or language missing.")
        return redirect(url_for('summarization'))

    # Translate using Google Translate
    translator = Translator()
    translated = translator.translate(summary_text, dest=language)
    translated_text = translated.text

    # Convert translated text to speech
    tts = gTTS(text=translated_text, lang=language)
    filename = f"summary_audio_{uuid.uuid4().hex}.mp3"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    tts.save(filepath)

    return render_template("summarization_result.html",
                           summary=summary_text,
                           language_name=language,
                           audio_file=filename)
#

def text_to_speech(text, lang='en'):
    tts = gTTS(text=text, lang=lang)
    audio_filename = f"audio_{uuid.uuid4().hex}.mp3"
    audio_path = os.path.join(app.config['UPLOAD_FOLDER'], audio_filename)
    tts.save(audio_path)
    return audio_path

def create_video_with_text(text, audio_path, duration_per_slide=5):
    # Split text into chunks for slides
    slides = []
    words_per_slide = 40  # adjust for readability

    words = text.split()
    for i in range(0, len(words), words_per_slide):
        slide_text = " ".join(words[i:i+words_per_slide])
        slides.append(slide_text)

    clips = []
    for slide_text in slides:
        txt_clip=TextClip(slide_text, font='Arial', color='white', size=(1280,720), method='caption', align='center')

        # txt_clip = TextClip(slide_text, fontsize=30, color='white', size=(1280,720), method='caption', align='center')
        txt_clip = txt_clip.set_duration(duration_per_slide).on_color(color=(0,0,0), col_opacity=1)
        clips.append(txt_clip)

    video = concatenate_videoclips(clips)

    # Load audio and set to video duration
    audio = AudioFileClip(audio_path)
    video = video.set_audio(audio)
    video = video.set_duration(audio.duration)  # sync durations

    # Save final video
    video_filename = f"video_{uuid.uuid4().hex}.mp4"
    video_path = os.path.join(app.config['UPLOAD_FOLDER'], video_filename)
    video.write_videofile(video_path, fps=24)

    return video_filename


@app.route('/video_generation', methods=['GET', 'POST'])
def video_generation():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        text = request.form.get('text')
        if not text or text.strip() == "":
            flash("Please enter some text to generate video.")
            return redirect(request.url)

        # Step 1: Convert text to speech
        audio_path = text_to_speech(text)

        # Step 2: Create video with text and audio
        video_filename = create_video_with_text(text, audio_path)

        flash("Video generated successfully!")
        return render_template('video_result.html', video_file=video_filename)

    return render_template('video_generation.html', username=session['username'])



####

import os
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import fitz  # PyMuPDF for PDF images
from docx import Document
from pptx import Presentation

# app = Flask(__name__)
# app.secret_key = 'your_secret_key'

# # Database setup
# basedir = os.path.abspath(os.path.dirname(__file__))
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'database.db')
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# app.config['UPLOAD_FOLDER'] = os.path.join(basedir, 'uploads')
# app.config['EXTRACT_FOLDER'] = os.path.join(basedir, 'extracted_images')

# os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
# os.makedirs(app.config['EXTRACT_FOLDER'], exist_ok=True)

# db = SQLAlchemy(app)


# -- Extract Diagrams / Figures --

def extract_images_from_pdf(pdf_path, output_folder):
    doc = fitz.open(pdf_path)
    for i in range(len(doc)):
        for img_index, img in enumerate(doc.get_page_images(i)):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            image_filename = f"pdf_page{i+1}_img{img_index}.{image_ext}"
            with open(os.path.join(output_folder, image_filename), "wb") as f:
                f.write(image_bytes)

def extract_images_from_docx(docx_path, output_folder):
    doc = Document(docx_path)
    rels = doc.part.rels
    for rel in rels:
        rel = rels[rel]
        if "image" in rel.target_ref:
            image = rel.target_part.blob
            image_name = rel.target_ref.split("/")[-1]
            with open(os.path.join(output_folder, image_name), "wb") as f:
                f.write(image)

def extract_images_from_pptx(pptx_path, output_folder):
    prs = Presentation(pptx_path)
    image_count = 0
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.shape_type == 13:  # Picture
                image = shape.image
                image_bytes = image.blob
                image_ext = image.ext
                image_filename = f"ppt_image_{image_count}.{image_ext}"
                with open(os.path.join(output_folder, image_filename), "wb") as f:
                    f.write(image_bytes)
                image_count += 1

@app.route('/extract_diagrams', methods=['GET', 'POST'])
def extract_diagrams():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        
        # Clear previous extracted images for user session
        user_extract_folder = os.path.join(app.config['EXTRACT_FOLDER'], str(session['user_id']))
        if os.path.exists(user_extract_folder):
            for f in os.listdir(user_extract_folder):
                os.remove(os.path.join(user_extract_folder, f))
        else:
            os.makedirs(user_extract_folder)

        # Save uploaded file
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        # Detect file type and extract images
        ext = filename.split('.')[-1].lower()
        try:
            if ext == 'pdf':
                extract_images_from_pdf(file_path, user_extract_folder)
            elif ext in ['docx', 'doc']:
                extract_images_from_docx(file_path, user_extract_folder)
            elif ext in ['pptx', 'ppt']:
                extract_images_from_pptx(file_path, user_extract_folder)
            else:
                flash('Unsupported file type for extraction')
                return redirect(request.url)
        except Exception as e:
            flash(f'Error during extraction: {str(e)}')
            return redirect(request.url)

        # List extracted images to display
        extracted_files = os.listdir(user_extract_folder)
        extracted_files = [f"/extracted_images/{session['user_id']}/{fname}" for fname in extracted_files]

        return render_template('extracted_images.html', images=extracted_files)

    return render_template('extract_diagrams.html')

@app.route('/extracted_images/<user_id>/<filename>')
def send_extracted_image(user_id, filename):
    directory = os.path.join(app.config['EXTRACT_FOLDER'], user_id)
    return send_from_directory(directory, filename)

#########################

def extract_key_terms(text, max_terms=10):
    # RAKE to extract key phrases
    rake = Rake()
    rake.extract_keywords_from_text(text)
    phrases = rake.get_ranked_phrases()
    # pick top N
    key_terms = phrases[:max_terms]
    return key_terms

def get_definition(term):
    # Try WordNet for definition (English only)
    synsets = wordnet.synsets(term)
    if synsets:
        # take first definition
        return synsets[0].definition()
    else:
        return ''

def generate_flashcards(text, num_flashcards=5):
    terms = extract_key_terms(text, max_terms=num_flashcards)
    flashcards = []
    for term in terms:
        definition = get_definition(term)
        flashcards.append({"term": term, "definition": definition})
    return flashcards

@app.route('/flashcards', methods=['GET', 'POST'])
def flashcards():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        # either you pass summary text or a larger text
        text = request.form.get('text')
        if not text or text.strip() == "":
            flash("Provide text to generate flashcards.")
            return redirect(request.url)

        cards = generate_flashcards(text, num_flashcards=7)
        return render_template('flashcards.html', cards=cards)

    return render_template('flashcards_input.html')


#### QUIZZ


# Load QG pipeline
# qg_pipeline = pipeline("text2text-generation", model="valhalla/t5-small-qg-prepend")

def get_distractors(answer):
    """Generate distractors for an answer using WordNet synonyms (simplistic)."""
    distractors = set()
    for syn in wordnet.synsets(answer):
        for lemma in syn.lemmas():
            name = lemma.name().replace('_', ' ')
            if name.lower() != answer.lower():
                distractors.add(name)
            if len(distractors) >= 3:
                break
        if len(distractors) >= 3:
            break
    return list(distractors)[:3]

# def generate_mcqs(text, num_questions=10):
#     # Split text into sentences
#     sentences = text.split('. ')
#     mcqs = []
    
#     for sent in sentences[:num_questions]:
#         input_text = "generate question: " + sent
#         question = qg_pipeline(input_text)[0]['generated_text']

#         # Extract answer (simple heuristic: last noun in sentence)
#         words = sent.split()
#         answer = words[-1] if words else ""
        
#         if not answer:
#             continue
        
#         # Generate distractors
#         distractors = get_distractors(answer)
        
#         # Make sure we have 3 distractors, else fill with dummy
#         while len(distractors) < 3:
#             distractors.append("OptionX")

#         options = distractors + [answer]
#         random.shuffle(options)
        
#         mcqs.append({
#             "question": question,
#             "options": options,
#             "answer": answer
#         })

#     return mcqs

from rake_nltk import Rake

# def generate_mcqs(text, num_questions=10):
#     rake = Rake()
#     rake.extract_keywords_from_text(text)
#     key_phrases = rake.get_ranked_phrases()[:num_questions]

#     mcqs = []
#     for phrase in key_phrases:
#         question = f"What is meant by '{phrase}'?"
#         options = [phrase, "Option 2", "Option 3", "Option 4"]  # Add distractors intelligently
#         correct_answer = phrase

#         mcqs.append({
#             "question": question,
#             "options": options,
#             "answer": correct_answer
#         })

#     return mcqs

    
@app.route('/quiz', methods=['GET', 'POST'])
def quiz():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Sample text for now; replace with uploaded doc text later
    text = "ChatGPT is an advanced language model developed by OpenAI..."

    def generate_mcqs(text, num_questions=10):
        rake = Rake()
        rake.extract_keywords_from_text(text)
        key_phrases = rake.get_ranked_phrases()

        if len(key_phrases) < num_questions + 3:
            num_questions = max(1, len(key_phrases) - 3)

        mcqs = []
        for i, phrase in enumerate(key_phrases[:num_questions]):
            question = f"What is meant by '{phrase}'?"

            # Generate distractors
            distractors = random.sample(
                [kp for kp in key_phrases if kp != phrase],
                min(3, len(key_phrases) - 1)
            )

            options = [phrase] + distractors
            random.shuffle(options)

            mcqs.append({
                "question": question,
                "options": options,
                "answer": phrase
            })

        return mcqs

    mcqs = generate_mcqs(text)

    return render_template("quiz.html", mcqs=mcqs, username=session.get('username'))


# --- Run App ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
