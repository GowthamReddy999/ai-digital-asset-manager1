from pptx import Presentation
from pptx.util import Inches, Pt

prs = Presentation()

# Slide 1: Title
slide_layout = prs.slide_layouts[0]
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
subtitle = slide.placeholders[1]
title.text = "AI Digital Asset Manager (Nexus)"
subtitle.text = "A smart, local platform for managing diverse digital assets securely.\n\nDeveloped by Gowtham"

# Slide 2: Problem Statement
slide_layout = prs.slide_layouts[1]
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
title.text = "The Problem"
content = slide.placeholders[1]
tf = content.text_frame
tf.text = "As digital assets grow, managing them becomes challenging:"
p = tf.add_paragraph()
p.text = "1. Difficult to find visual content using text."
p.level = 1
p = tf.add_paragraph()
p.text = "2. Manual tagging of images and documents is time-consuming."
p.level = 1
p = tf.add_paragraph()
p.text = "3. Lack of privacy with cloud-based solutions."
p.level = 1
p = tf.add_paragraph()
p.text = "4. Disorganized asset types (videos, code, PDFs, images)."
p.level = 1

# Slide 3: The Solution (AI DAM)
slide = prs.slides.add_slide(prs.slide_layouts[1])
slide.shapes.title.text = "Our Solution"
tf = slide.placeholders[1].text_frame
tf.text = "A fully offline, AI-powered Digital Asset Manager:"
p = tf.add_paragraph(); p.text = "Multi-Modal AI Search: Search images using natural language (powered by CLIP)."; p.level = 1
p = tf.add_paragraph(); p.text = "Automated Tagging: AI automatically tags images, reads documents, and parses code files."; p.level = 1
p = tf.add_paragraph(); p.text = "Hybrid Search: Uses FAISS for semantic image search and SQLite for keyword-based document matching."; p.level = 1
p = tf.add_paragraph(); p.text = "100% Local Processing: Data never leaves your machine, ensuring complete privacy."; p.level = 1

# Slide 4: Technology Stack
slide = prs.slides.add_slide(prs.slide_layouts[1])
slide.shapes.title.text = "Technology Stack"
tf = slide.placeholders[1].text_frame
tf.text = "Modern and robust technologies used:"
p = tf.add_paragraph(); p.text = "Backend Framework: FastAPI (Python) for rapid, asynchronous endpoints."; p.level = 1
p = tf.add_paragraph(); p.text = "Database & Indexing: SQLite for metadata, FAISS for high-speed vector semantic search."; p.level = 1
p = tf.add_paragraph(); p.text = "AI Models: Hugging Face 'transformers' (BLIP for image captioning, CLIP for multi-modal embeddings)."; p.level = 1
p = tf.add_paragraph(); p.text = "Frontend UI: Vanilla JS, HTML5, Vanilla CSS with responsive Glassmorphism design."; p.level = 1

# Slide 5: Key Features & Architecture
slide = prs.slides.add_slide(prs.slide_layouts[1])
slide.shapes.title.text = "Architecture & Features"
tf = slide.placeholders[1].text_frame
tf.text = "How the system operates:"
p = tf.add_paragraph(); p.text = "Smart Ingestion: Uploads trigger asynchronous model processing."; p.level = 1
p = tf.add_paragraph(); p.text = "The Modality Gap Solved: System intelligently splits query execution depending on document vs. visual intent."; p.level = 1
p = tf.add_paragraph(); p.text = "User Interface: Built-in login screen, interactive filtering by file type, and inline delete functionality."; p.level = 1

# Slide 6: Future Roadmap
slide = prs.slides.add_slide(prs.slide_layouts[1])
slide.shapes.title.text = "Future Roadmap"
tf = slide.placeholders[1].text_frame
tf.text = "Enhancements planned for future iterations:"
p = tf.add_paragraph(); p.text = "Video Frame Analysis: Use AI to extract frames and auto-tag video content natively."; p.level = 1
p = tf.add_paragraph(); p.text = "Cloud Sync & OAuth: Securely sync to cloud storage with full Google OAuth integration."; p.level = 1
p = tf.add_paragraph(); p.text = "Production Database: Migrate from SQLite to PostgreSQL for massive enterprise scale."; p.level = 1

prs.save('/home/gowtham/Documents/ai-digital-asset-manager/AI_Digital_Asset_Manager_Presentation.pptx')
print("Presentation successfully created at /home/gowtham/Documents/ai-digital-asset-manager/AI_Digital_Asset_Manager_Presentation.pptx")
