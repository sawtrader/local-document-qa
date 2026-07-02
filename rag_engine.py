import requests
import hashlib
import os
import chromadb
from pypdf import PdfReader

EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "llama3.1:8b"
OLLAMA_BASE = "http://localhost:11434"
DB_PATH = "./chroma_db"

db_client = chromadb.PersistentClient(path=DB_PATH)

def check_ollama():
    try:
        requests.get(OLLAMA_BASE, timeout=5)
        return True
    except:
        return False

def get_embedding(text):
    """Minta Ollama untuk embed teks jadi vektor angka."""
    response = requests.post(
        f"{OLLAMA_BASE}/api/embeddings",
        json={"model": EMBED_MODEL, "prompt": text},
        timeout=30
    )
    return response.json()["embedding"]

def get_collection():
    return db_client.get_or_create_collection(name="documents")

def has_documents():
    """Cek apakah sudah ada dokumen di database."""
    try:
        col = get_collection()
        return col.count() > 0
    except:
        return False

def chunk_text(text, chunk_size=100, overlap=15):
    """Split teks jadi potongan-potongan kecil dengan overlap."""
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        if len(chunk) > 50:
            chunks.append(chunk)
    return chunks

def process_pdf(filepath, progress_callback=None):
    """
    Baca PDF → potong jadi chunks → embed tiap chunk → simpan ke ChromaDB.
    Return: (jumlah halaman, jumlah chunks)
    """
    reader = PdfReader(filepath)
    total_pages = len(reader.pages)
    collection = get_collection()

    filename = os.path.basename(filepath)
    all_chunks = []
    all_metas = []
    all_ids = []

    for page_num, page in enumerate(reader.pages):
        text = page.extract_text()
        if not text or not text.strip():
            continue

        chunks = chunk_text(text)
        for i, chunk in enumerate(chunks):
            chunk_id = hashlib.md5(
                f"{filename}-p{page_num}-c{i}".encode()
            ).hexdigest()
            all_chunks.append(chunk)
            all_metas.append({
                "page": page_num + 1,
                "source": filename
            })
            all_ids.append(chunk_id)

        if progress_callback:
            progress_callback(page_num + 1, total_pages)

    # Embed dan simpan ke ChromaDB
    total_chunks = len(all_chunks)
    for i, (chunk, meta, chunk_id) in enumerate(zip(all_chunks, all_metas, all_ids)):
        embedding = get_embedding(chunk)
        collection.upsert(
            documents=[chunk],
            embeddings=[embedding],
            metadatas=[meta],
            ids=[chunk_id]
        )

    return total_pages, total_chunks

def ask(question):
    """
    1. Embed pertanyaan
    2. Cari chunks yang paling relevan di ChromaDB
    3. Kirim ke LLM untuk dijawab
    Return: (jawaban, list sumber halaman)
    """
    collection = get_collection()

    q_embedding = get_embedding(question)
    results = collection.query(
        query_embeddings=[q_embedding],
        n_results=3
    )

    if not results["documents"] or not results["documents"][0]:
        return "No relevant information found in the document.", []

    context_parts = []
    sources = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        page = meta.get("page", "?")
        src = meta.get("source", "document")
        context_parts.append(f"[{src} — Page {page}]\n{doc}")
        sources.append(f"Page {page}")

    context = "\n\n".join(context_parts)

    prompt = f"""You are a helpful document assistant. Answer the question using ONLY 
the context provided. If the answer is not in the context, say exactly: 
"I couldn't find relevant information about this in the document."

Context:
{context}

Question: {question}

Answer:"""

    response = requests.post(
        f"{OLLAMA_BASE}/api/generate",
        json={
            "model": LLM_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.1}
        },
        timeout=120
    )

    answer = response.json()["response"].strip()
    unique_sources = sorted(list(set(sources)))
    return answer, unique_sources

def clear_db():
    """Hapus semua dokumen dari database."""
    try:
        db_client.delete_collection("documents")
        return True
    except:
        return False