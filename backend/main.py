from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
import os
import shutil

from database import get_db, Asset
import ai_utils
import file_utils

app = FastAPI(title="AI Digital Asset Manager")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)
os.makedirs("db", exist_ok=True)

@app.post("/upload")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    file_type = file.content_type
    tags = []
    content_text = ""
    embedding = None

    if file_type and file_type.startswith("image/"):
        caption, img_tags = ai_utils.extract_image_tags(file_path)
        tags = img_tags
        content_text = caption
        embedding = ai_utils.get_image_embedding(file_path)
    else:
        # Extract text for docs, pdf, ppt, and code
        content_text = file_utils.process_file_content(file_path, file_type)
        tags = ai_utils.extract_text_tags(content_text)
        embedding = ai_utils.get_text_embedding(content_text if content_text else file.filename)

    # Fallback: if no tags were generated (e.g., for videos or empty files), use the filename
    if not tags:
        import re
        name_without_ext = os.path.splitext(file.filename)[0]
        filename_tags = [t.lower() for t in re.split(r'[^a-zA-Z0-9]+', name_without_ext) if len(t) > 2]
        tags = list(set(filename_tags))

    # Store in DB
    asset = Asset(
        filename=file.filename,
        file_path=file_path,
        file_type=file_type,
        tags=",".join(tags),
        content_text=content_text
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)

    # Add to FAISS
    if embedding is not None:
        ai_utils.add_to_index(asset.id, embedding)

    return {
        "message": "File uploaded and processed successfully",
        "asset_id": asset.id,
        "filename": asset.filename,
        "tags": tags
    }

@app.get("/search")
def search_assets(q: str, db: Session = Depends(get_db)):
    if not q:
        return []
        
    query_emb = ai_utils.get_text_embedding(q)
    results = ai_utils.search_index(query_emb, top_k=20)
    
    response = []
    seen_ids = set()
    
    # 1. Exact/Partial keyword match from Database (Great for documents, filenames, and manually edited tags)
    keyword_assets = db.query(Asset).filter(
        (Asset.tags.ilike(f"%{q}%")) | (Asset.filename.ilike(f"%{q}%"))
    ).all()
    
    for a in keyword_assets:
        seen_ids.add(a.id)
        response.append({
            "id": a.id,
            "filename": a.filename,
            "file_type": a.file_type,
            "tags": a.tags.split(",") if a.tags else [],
            "upload_date": a.upload_date,
            "distance": 1.4  # Synthetic high similarity score for exact keyword matches
        })

    # 2. AI Semantic Search via FAISS (Apply ONLY to images to avoid the text-to-text modality gap)
    for res in results:
        if res['db_id'] in seen_ids:
            continue
            
        asset = db.query(Asset).filter(Asset.id == res['db_id']).first()
        if asset and asset.file_type and asset.file_type.startswith("image/"):
            seen_ids.add(asset.id)
            response.append({
                "id": asset.id,
                "filename": asset.filename,
                "file_type": asset.file_type,
                "tags": asset.tags.split(",") if asset.tags else [],
                "upload_date": asset.upload_date,
                "distance": res['distance']
            })
            
    # Sort results so the most relevant appear first
    response.sort(key=lambda x: x['distance'])
    return response

@app.get("/files/{asset_id}")
def get_file(asset_id: int, db: Session = Depends(get_db)):
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset or not os.path.exists(asset.file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(asset.file_path)

@app.get("/assets")
def get_all_assets(db: Session = Depends(get_db)):
    assets = db.query(Asset).order_by(Asset.upload_date.desc()).all()
    valid_assets = []
    for a in assets:
        if os.path.exists(a.file_path):
            valid_assets.append({
                "id": a.id,
                "filename": a.filename,
                "file_type": a.file_type,
                "tags": a.tags.split(",") if a.tags else [],
                "upload_date": a.upload_date
            })
        else:
            db.delete(a)
    db.commit()
    return valid_assets

from fastapi.staticfiles import StaticFiles

@app.delete("/files/{asset_id}")
def delete_asset(asset_id: int, db: Session = Depends(get_db)):
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="File not found")
    
    if os.path.exists(asset.file_path):
        os.remove(asset.file_path)
        
    db.delete(asset)
    db.commit()
    return {"message": "Asset deleted successfully"}

app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
