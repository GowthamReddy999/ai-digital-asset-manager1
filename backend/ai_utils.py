import os
import faiss
import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from transformers import BlipProcessor, BlipForConditionalGeneration
from sklearn.feature_extraction.text import TfidfVectorizer
from PIL import Image

# Initialize models
print("Loading AI Models...")

# 1. CLIP for Embeddings (Text & Images in same space)
clip_model = SentenceTransformer('clip-ViT-B-32')

# 2. BLIP for Image Captioning -> Auto tagging
blip_processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
blip_model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

# FAISS Vector Database
FAISS_INDEX_PATH = "./faiss_index/assets.index"
INDEX_MAPPING_PATH = "./faiss_index/mapping.npy"

embedding_dim = 512

os.makedirs("./faiss_index", exist_ok=True)

if os.path.exists(FAISS_INDEX_PATH) and os.path.exists(INDEX_MAPPING_PATH):
    index = faiss.read_index(FAISS_INDEX_PATH)
    id_mapping = np.load(INDEX_MAPPING_PATH).tolist()
else:
    index = faiss.IndexFlatL2(embedding_dim)
    id_mapping = []

def save_faiss():
    faiss.write_index(index, FAISS_INDEX_PATH)
    np.save(INDEX_MAPPING_PATH, np.array(id_mapping))

def add_to_index(db_id: int, embedding: np.ndarray):
    faiss_id = index.ntotal
    index.add(np.array([embedding]).astype('float32'))
    id_mapping.append(db_id)
    save_faiss()

def search_index(query_embedding: np.ndarray, top_k: int = 10, threshold: float = 1.52):
    if index.ntotal == 0:
        return []
    distances, indices = index.search(np.array([query_embedding]).astype('float32'), top_k)
    results = []
    for dist, idx in zip(distances[0], indices[0]):
        if idx != -1 and dist < threshold:
            results.append({"db_id": int(id_mapping[idx]), "distance": float(dist)})
    return results

def extract_image_tags(image_path: str):
    image = Image.open(image_path).convert('RGB')
    inputs = blip_processor(image, return_tensors="pt")
    out = blip_model.generate(**inputs)
    caption = blip_processor.decode(out[0], skip_special_tokens=True)
    
    # Very simple word extraction for tags
    tags = [word.strip('.,!?"') for word in caption.split() if len(word) > 3]
    return caption, list(set(tags))

def extract_text_tags(text: str, top_n: int = 5):
    if not text.strip():
        return []
    try:
        vectorizer = TfidfVectorizer(stop_words='english', max_features=top_n)
        vectorizer.fit([text])
        return list(vectorizer.vocabulary_.keys())
    except:
        return []

def get_image_embedding(image_path: str):
    image = Image.open(image_path).convert('RGB')
    return clip_model.encode(image, normalize_embeddings=True)

def get_text_embedding(text: str):
    return clip_model.encode(text, normalize_embeddings=True)
