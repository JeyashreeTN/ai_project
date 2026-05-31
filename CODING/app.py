from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from gtts import gTTS
# from moviepy.editor import *
from moviepy import TextClip, concatenate_videoclips, AudioFileClip, ImageClip, ColorClip, CompositeVideoClip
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
import groq
from dotenv import load_dotenv

load_dotenv()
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
app.config['STATIC_FOLDER'] = os.path.join(basedir, 'static')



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
    documents_count = db.Column(db.Integer, default=0)
    tasks_count = db.Column(db.Integer, default=0)
    study_hours = db.Column(db.Float, default=0.0)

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

@app.route('/dashboard-data')
def dashboard_data():
    if 'user_id' not in session:
        return {'error': 'Unauthorized'}, 401
    user = db.session.get(User, session['user_id'])
    return {
        'documents': user.documents_count,
        'tasks': user.tasks_count,
        'study_hours': round(user.study_hours, 2)
    }

@app.route('/track-study-time', methods=['POST'])
def track_study_time():
    if 'user_id' not in session:
        return {'error': 'Unauthorized'}, 401
    user = db.session.get(User, session['user_id'])
    user.study_hours += (1.0 / 60.0)
    db.session.commit()
    return {'status': 'success'}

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

def summarize_text(text, num_sentences=10, language="english"):
    try:
        client = groq.Groq()
        prompt = f"""You are an expert summarizer. Summarize the following text.
Provide a high-quality, natural-sounding summary in {language}. 
The summary should be formatted as a clear, concise bulleted list with roughly {num_sentences} key points. 
CRITICAL INSTRUCTION: You must synthesize the information and write the summary entirely in your own words. Do not copy exact sentences or phrases from the original text. Do not include any introductory or concluding conversational text, just output the bullet points.

Text to summarize:
{text}"""

        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.5,
            max_tokens=2048,
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error calling Groq API: {e}")
        return "An error occurred while generating the summary."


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

        # Summarize text with a much higher sentence count to aim for ~1000 words
        summary = summarize_text(extracted_text, num_sentences=10, language=lang)

        # Generate TTS audio for the summary
        tts = gTTS(text=summary, lang=lang)
        audio_filename = f"{uuid.uuid4()}.mp3"
        audio_path = os.path.join(app.config['UPLOAD_FOLDER'], audio_filename)
        tts.save(audio_path)

        user = db.session.get(User, session['user_id'])
        user.documents_count += 1
        user.tasks_count += 1
        db.session.commit()

        return render_template("summarization_result.html",
                               summary=summary,
                               original_text=extracted_text[:5000],
                               filename=filename,
                               audio_file=audio_filename)

    return render_template("summarization.html", username=session['username'])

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

    user = db.session.get(User, session['user_id'])
    user.tasks_count += 1
    db.session.commit()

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

# MoviePy Compatibility Helpers
def moviepy_set_duration(clip, duration):
    if hasattr(clip, 'with_duration'):
        return clip.with_duration(duration)
    return clip.set_duration(duration)

def moviepy_resize(clip, width, height):
    if hasattr(clip, 'resized'):
        return clip.resized(width=width, height=height)
    return clip.resize(newsize=(width, height))

def moviepy_set_position(clip, position):
    if hasattr(clip, 'with_position'):
        return clip.with_position(position)
    return clip.set_position(position)

def moviepy_set_opacity(clip, opacity):
    if hasattr(clip, 'with_opacity'):
        return clip.with_opacity(opacity)
    return clip.set_opacity(opacity)

def moviepy_crossfadein(clip, duration):
    if hasattr(clip, 'with_effects'):
        # Try-except for very specific v2 sub-versions
        try:
            from moviepy.video.fx import crossfadein
            return clip.with_effects([crossfadein(duration)])
        except ImportError:
            pass
    if hasattr(clip, 'crossfadein'):
        return clip.crossfadein(duration)
    return clip

def create_video_with_text(text, audio_path):
    # Load audio first to determine total duration
    audio = AudioFileClip(audio_path)
    total_duration = audio.duration

    # Background assets
    assets_dir = os.path.join(app.config['STATIC_FOLDER'], 'assets')
    bg_assets = [
        os.path.join(assets_dir, 'science_bg.png'),
        os.path.join(assets_dir, 'tech_bg.png'),
        os.path.join(assets_dir, 'history_bg.png')
    ]
    # Filter only existing ones
    bg_assets = [bg for bg in bg_assets if os.path.exists(bg)]

    # Split text into chunks for slides
    slides = []
    words_per_slide = 25  # Slightly fewer for better aesthetics

    words = text.split()
    for i in range(0, len(words), words_per_slide):
        slide_text = " ".join(words[i:i+words_per_slide])
        slides.append(slide_text)

    if not slides:
        slides = ["No content available"]

    # Calculate duration per slide to stay in sync with audio
    duration_per_slide = total_duration / len(slides)

    clips = []
    for i, slide_text in enumerate(slides):
        # 1. Background
        if bg_assets:
            bg_img = bg_assets[i % len(bg_assets)]
            bg_clip = ImageClip(bg_img)
        else:
            bg_clip = ColorClip(size=(1280, 720), color=(0,0,0))
        
        # 2. Overlay for readability
        overlay = ColorClip(size=(1280, 720), color=(0,0,0))
        
        # 3. Text
        try:
            txt_clip = TextClip(text=slide_text, 
                                font='Courier-New' if os.name == 'nt' else 'Liberation-Sans', 
                                color='white', 
                                size=(1000, 500), 
                                method='caption', 
                                text_align='center')
        except Exception:
            txt_clip = TextClip(text=slide_text, color='white', size=(1000, 500), method='caption', text_align='center')

        # Layer and timing using helpers
        bg_clip = moviepy_set_duration(bg_clip, duration_per_slide)
        bg_clip = moviepy_resize(bg_clip, 1280, 720)
        
        overlay = moviepy_set_duration(overlay, duration_per_slide)
        overlay = moviepy_set_opacity(overlay, 0.5)
        
        txt_clip = moviepy_set_duration(txt_clip, duration_per_slide)
        txt_clip = moviepy_set_position(txt_clip, 'center')
        
        try:
            comp_clip = CompositeVideoClip([bg_clip, overlay, txt_clip], size=(1280, 720))
            comp_clip = moviepy_set_duration(comp_clip, duration_per_slide)
            
            # Smooth transition
            if i > 0:
                comp_clip = moviepy_crossfadein(comp_clip, 1.0)
            
            clips.append(comp_clip)
        except Exception as e:
            # Absolute last resort fallback to text-only if composition fails
            print(f"Composition failed for slide {i}: {e}")
            txt_clip = moviepy_set_duration(txt_clip, duration_per_slide)
            clips.append(txt_clip)

    # Concatenate with compose method to handle overlays/transitions correctly
    video = concatenate_videoclips(clips, method="compose")

    # Load audio and set to video duration
    audio = AudioFileClip(audio_path)
    try:
        # MoviePy v2
        video = video.with_audio(audio)
        video = video.with_duration(audio.duration)
    except AttributeError:
        # MoviePy v1
        video = video.set_audio(audio)
        video = video.set_duration(audio.duration)

    # Save final video
    video_filename = f"video_{uuid.uuid4().hex}.mp4"
    video_path = os.path.join(app.config['UPLOAD_FOLDER'], video_filename)
    video.write_videofile(video_path, fps=24, codec="libx264")

    return video_filename


@app.route('/video_generation', methods=['GET', 'POST'])
def video_generation():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        text = request.form.get('text')
        file = request.files.get('file')
        
        # If a file is provided, it takes precedence as the "PDF Summary" option
        if file and file.filename != '':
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
            
            # Summarize the file content for the video (heavy summary for length)
            text = summarize_text(extracted_text, num_sentences=80)
        
        if not text or text.strip() == "":
            flash("Please enter some text or upload a file to generate video.")
            return redirect(request.url)

        # Ensure text is not exceeding a reasonable limit for MoviePy (e.g. 1000 words)
        words = text.split()
        if len(words) > 1000:
            text = " ".join(words[:1000])

        # Step 1: Convert text to speech
        audio_path = text_to_speech(text)

        # Step 2: Create video with text and audio
        # Note: audio_path is used inside create_video_with_text to sync duration
        video_filename = create_video_with_text(text, audio_path)

        user = db.session.get(User, session['user_id'])
        if file and file.filename != '':
            user.documents_count += 1
        user.tasks_count += 1
        db.session.commit()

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

        user = db.session.get(User, session['user_id'])
        user.documents_count += 1
        user.tasks_count += 1
        db.session.commit()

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

def get_definition(term, context_text=""):
    """
    Improved Lesk algorithm to find the most contextually relevant definition.
    It counts the overlap between the definition (and examples) and the provided context.
    """
    synsets = wordnet.synsets(term.replace(' ', '_'))
    if not synsets:
        synsets = wordnet.synsets(term)
        if not synsets: return ''
    
    if not context_text or len(synsets) == 1:
        return synsets[0].definition()
    
    # Simple Lesk implementation
    stop_words = set(nltk.corpus.stopwords.words('english'))
    context_words = set([w.lower() for w in nltk.word_tokenize(context_text) if w.isalnum() and w.lower() not in stop_words])
    
    best_sense = synsets[0]
    max_overlap = -1
    
    for sense in synsets:
        # Signature: definition + examples + synonyms
        signature_text = sense.definition()
        for example in sense.examples():
            signature_text += " " + example
        for lemma in sense.lemmas():
            signature_text += " " + lemma.name().replace('_', ' ')
            
        signature = set([w.lower() for w in nltk.word_tokenize(signature_text) if w.isalnum() and w.lower() not in stop_words])
        
        overlap = len(signature.intersection(context_words))
        
        # Heuristic: prioritize nouns for biological terms if context has 'organism' or 'life'
        if overlap > 0:
            if sense.pos() == 'n' and any(kw in context_words for kw in ['organism', 'living', 'biology', 'nature', 'life']):
                overlap += 1 
        
        if overlap > max_overlap:
            max_overlap = overlap
            best_sense = sense
            
    return best_sense.definition()

def generate_flashcards(text, num_flashcards=5):
    terms = extract_key_terms(text, max_terms=num_flashcards)
    flashcards = []
    for term in terms:
        definition = get_definition(term, context_text=text)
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


@app.route('/quiz', methods=['GET', 'POST'])
def quiz():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    text = "Machine learning is a vital technology that enables computers to learn from data and improve their performance without being explicitly programmed. It addresses the growing need to analyze vast amounts of information quickly and accurately, which is beyond human capacity. In today’s digital age, machine learning drives innovations in fields such as healthcare, finance, marketing, and autonomous systems. By recognizing patterns, predicting outcomes, and automating decision-making, it helps businesses optimize operations and personalize user experiences. The ability to process big data efficiently makes machine learning essential for advancements like natural language processing, image recognition, and fraud detection. Moreover, as industries generate increasing volumes of complex data, traditional programming methods become insufficient, highlighting the necessity of adaptive learning algorithms. This technology fosters smarter technologies, leading to improved diagnostics, customer insights, and safer transportation. Ultimately, machine learning is the foundation for the future of artificial intelligence, enabling systems to become more intelligent, responsive, and capable of solving complex problems with minimal human intervention."  # Replace with your uploaded text later

    def generate_mcqs(text, num_questions=5):
        rake = Rake()
        rake.extract_keywords_from_text(text)
        key_phrases = rake.get_ranked_phrases()
        
        # Split text into sentences for context
        sentences = nltk.sent_tokenize(text)

        # Ensure we have enough key phrases
        if len(key_phrases) < num_questions + 3:
            num_questions = max(1, len(key_phrases) - 3)

        mcqs = []
        for i, phrase in enumerate(key_phrases[:num_questions]):
            # Find a sentence containing the phrase
            question_sentence = ""
            for sent in sentences:
                if phrase.lower() in sent.lower():
                    # Replace the phrase with a blank
                    import re
                    # Case insensitive replacement
                    pattern = re.compile(re.escape(phrase), re.IGNORECASE)
                    question_sentence = pattern.sub("_______", sent)
                    break
            
            # Fallback if no sentence is found (shouldn't happen with RAKE)
            if not question_sentence:
                question_sentence = f"What term describes '{phrase}' in this context?"

            # Get distractors (other key phrases)
            distractors = random.sample(
                [kp for kp in key_phrases if kp != phrase],
                min(3, len(key_phrases) - 1)
            )

            options = [phrase] + distractors
            random.shuffle(options)

            mcqs.append({
                "question": question_sentence,
                "options": options,
                "answer": phrase
            })

        return mcqs

    if request.method == 'GET':
        mcqs = generate_mcqs(text, num_questions=5)
        session['mcqs'] = mcqs
        return render_template('quiz.html', mcqs=mcqs, username=session.get('username'))

    else:
        mcqs = session.get('mcqs', [])
        score = 0
        total = len(mcqs)
        user_answers = {}
        for i in range(total):
            selected = request.form.get(f'q{i}')
            user_answers[f'q{i}'] = selected
            answer = request.form.get(f'answer{i}')
            if selected == answer:
                score += 1
        
        return render_template('result.html', 
                               score=score, 
                               total=total, 
                               username=session.get('username'),
                               mcqs=mcqs,
                               user_answers=user_answers,
                               enumerate=enumerate)


# --- Run App ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
