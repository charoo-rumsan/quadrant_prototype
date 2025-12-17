from fastapi import APIRouter, UploadFile, File
from services import document_loader, qdrant_client1, text_splitter, embeddings
from langchain_community.document_loaders import PyPDFLoader
import tempfile
import os

router = APIRouter()

@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    # -------------------------
    # Handle PDF files
    # -------------------------
    if file.filename.lower().endswith(".pdf"):
        # Save PDF to a temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        # Load PDF using file path
        loader = PyPDFLoader(tmp_path)
        documents = loader.load()

        # Combine pages
        text = " ".join(doc.page_content for doc in documents)

        # Delete temp file
        os.remove(tmp_path)

    # -------------------------
    # Handle text files
    # -------------------------
    else:
        text = await document_loader.load_file(file)

    # Split text into chunks
    chunks = text_splitter.split_text(text)

    # Create embeddings
    vectors = embeddings.create_embeddings(chunks)

    # Store in Qdrant WITH filename metadata
    qdrant_client1.store_vectors(
        chunks=chunks,
        vectors=vectors,
        filename=file.filename
    )

    return {
        "filename": file.filename,
        "chunks_created": len(chunks)
    }
