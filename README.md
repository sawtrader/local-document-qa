# 📄 Local Document Q&A System

> Chat with any PDF using 100% local AI — zero cloud costs, 
> complete data privacy. Your documents never leave your machine.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Gradio](https://img.shields.io/badge/Gradio-6.x-orange)
![Ollama](https://img.shields.io/badge/Ollama-LLaMA3.1-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

📸 Demo

<img width="1917" height="930" alt="Local Documents Q A" src="https://github.com/user-attachments/assets/39100e74-c469-4724-b65a-848dc7d85f70" />


## ✨ Features

- **Upload any PDF** — supports single or multiple documents
- **Local AI processing** — LLaMA 3.1 8B runs entirely on your GPU
- **Source citation** — every answer includes exact page references
- **Vector search** — ChromaDB stores embeddings for fast retrieval
- **100% private** — zero data sent to external APIs

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| UI | Gradio 6.x |
| LLM | Ollama + LLaMA 3.1 8B |
| Embeddings | Ollama + nomic-embed-text |
| Vector DB | ChromaDB (local) |
| PDF Parser | PyPDF |
| Hardware | NVIDIA RTX 3060 (GPU-accelerated) |

---

## 🚀 Installation

**1. Clone the repository**
```bash
git clone https://github.com/sawtrader/local-document-qa.git
cd local-document-qa
```

**2. Install dependencies**
```bash
pip install gradio chromadb pypdf requests
```

**3. Install Ollama models**
```bash
ollama pull llama3.1:8b
ollama pull nomic-embed-text
ollama serve
```

**4. Run the app**
```bash
python app.py
```

Open your browser at `http://127.0.0.1:7860`

---

## 📖 Usage

1. Upload a PDF file using the left panel
2. Click **🔄 Proses Dokumen** and wait for processing
3. Ask any question about the document
4. AI answers with exact page references

---

## 💼 Business Use Cases

- **Legal firms** — query contracts and legal documents privately
- **Medical clinics** — search through patient records locally
- **Consultants** — extract insights from confidential reports
- **Researchers** — chat with academic papers and books

---

## 📋 Project Structure
local-document-qa/


├── rag_engine.py   # RAG logic (embed, store, retrieve, answer)

├── app.py          # Gradio UI

└── README.md

---

*Built with Python + Local LLM | GPU-accelerated on NVIDIA RTX 3060 - created by Surya Adriwiranata*
