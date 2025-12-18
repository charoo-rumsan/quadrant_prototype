# main.py
from fastapi import FastAPI
from routes import upload, search, delete

app = FastAPI(title="Vector DB File Uploader")

app.include_router(upload.router, prefix="/upload", tags=["Upload"])
app.include_router(search.router, prefix="/search", tags=["Search"])
app.include_router(delete.router, prefix="/delete", tags=["Delete"])

@app.get("/")
def root():
    return {"message": "Welcome to Vector DB Uploader!"}