# Quadrant - Document Management and Search System

Quadrant is a FastAPI-based document management system that enables efficient document storage and semantic search capabilities using Qdrant vector database and LangChain's text processing tools.

## Features

- **Document Upload**: Upload and process various document formats including PDF and plain text files
- **Semantic Search**: Perform similarity-based searches within your documents
- **Vector Embeddings**: Utilizes sentence transformers for generating document embeddings
- **Chunking**: Intelligent text splitting for efficient processing and retrieval
- **RESTful API**: Easy integration with other services

## Tech Stack

- **Backend**: FastAPI
- **Vector Database**: Qdrant
- **NLP**: LangChain, Sentence Transformers
- **Document Processing**: PyPDF2, langchain-text-splitters
- **Dependency Management**: Python 3.11+

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd quadrant
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   Create a `.env` file in the root directory with the following variables:
   ```
   QDRANT_URL=your_qdrant_url
   QDRANT_API_KEY=your_qdrant_api_key
   ```

## Usage

1. Start the FastAPI server:
   ```bash
   uvicorn main:app --reload
   ```

2. The API will be available at `http://localhost:8000`

### API Endpoints

- **GET /** - Welcome message
- **POST /upload/** - Upload a document
  - Accepts: PDF or text files
  - Returns: Filename and number of chunks created

- **GET /search/** - Search within documents
  - Parameters:
    - `filename`: Exact filename to search in
    - `top_k`: Number of results to return (default: 10)

- **DELETE /delete/** - Delete a document
  - Parameters:
    - `filename`: Exact filename to delete

## Project Structure

```
quadrant/
├── app/
│   └── main.py           # FastAPI application entry point
├── models/
│   └── schemas.py        # Pydantic models
├── routes/
│   ├── upload.py        # File upload endpoints
│   ├── search.py        # Search endpoints
│   └── delete.py        # Document deletion endpoints
├── services/
│   ├── document_loader.py  # Document loading utilities
│   ├── embeddings.py      # Text embedding generation
│   ├── qdrant_client1.py  # Qdrant database operations
│   └── text_splitter.py   # Text chunking logic
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

#uvicorn main:app --reload --port 5000
