from sentence_transformers import SentenceTransformer

# Load embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')

def create_embeddings(text_list):
    vectors = model.encode(text_list).tolist()
    return vectors
