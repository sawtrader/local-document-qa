import gradio as gr
from rag_engine import check_ollama, process_pdf, ask, has_documents, clear_db

def upload_and_process(file):
    if file is None:
        return "❌ Tidak ada file yang diupload.", gr.update(interactive=False)
    if not check_ollama():
        return "❌ Ollama tidak berjalan. Jalankan 'ollama serve' di terminal lain.", gr.update(interactive=False)
    try:
        pages, chunks = process_pdf(file.name)
        return (
            f"✅ Selesai! {pages} halaman → {chunks} chunks tersimpan.\n"
            f"Sekarang bisa mulai tanya jawab di kolom kanan.",
            gr.update(interactive=True)
        )
    except Exception as e:
        return f"❌ Error: {str(e)}", gr.update(interactive=False)

def chat_response(question, history):
    if not question.strip():
        return history, ""

    history = history or []

    if not check_ollama():
        history = history + [
            {"role": "user", "content": question},
            {"role": "assistant", "content": "❌ Ollama tidak berjalan. Jalankan 'ollama serve' di terminal lain."}
        ]
        return history, ""

    if not has_documents():
        history = history + [
            {"role": "user", "content": question},
            {"role": "assistant", "content": "❌ Belum ada dokumen. Upload dan proses PDF dulu di kolom kiri."}
        ]
        return history, ""

    try:
        answer, sources = ask(question)
        if sources:
            full_answer = f"{answer}\n\n📄 Sumber: {', '.join(sources)}"
        else:
            full_answer = answer
    except Exception as e:
        full_answer = f"❌ Error saat generate jawaban: {str(e)}"

    history = history + [
        {"role": "user", "content": question},
        {"role": "assistant", "content": full_answer}
    ]
    return history, ""

def clear_all():
    clear_db()
    return [], "🗑️ Database dikosongkan. Upload PDF baru untuk mulai.", gr.update(interactive=False)

# --- UI ---
with gr.Blocks(title="Local Document Q&A") as app:

    gr.Markdown("# 📄 Local Document Q&A System")
    gr.Markdown(
        "Chat dengan dokumen PDF menggunakan **100% local AI** — "
        "zero cloud costs, data tetap privat di komputermu."
    )

    with gr.Row():

        # KOLOM KIRI — Upload
        with gr.Column(scale=1):
            gr.Markdown("### 📂 Upload Dokumen")
            pdf_upload = gr.File(
                label="Pilih file PDF",
                file_types=[".pdf"]
            )
            process_btn = gr.Button(
                "🔄 Proses Dokumen",
                variant="primary"
            )
            status_box = gr.Textbox(
                label="Status",
                value="Belum ada dokumen diupload.",
                interactive=False,
                lines=4
            )
            clear_btn = gr.Button(
                "🗑️ Clear Database",
                variant="secondary"
            )
            gr.Markdown(
                "**Cara pakai:**\n"
                "1. Upload file PDF\n"
                "2. Klik Proses Dokumen\n"
                "3. Tunggu sampai status ✅\n"
                "4. Tanya apapun di kolom kanan"
            )

        # KOLOM KANAN — Chat
        with gr.Column(scale=2):
            gr.Markdown("### 💬 Tanya Jawab")
            chatbot = gr.Chatbot(
                height=450,
                label="Percakapan"
            )
            question_box = gr.Textbox(
                label="Pertanyaanmu",
                lines=2,
                interactive=False
            )
            send_btn = gr.Button("Kirim ↗", variant="primary")

    # --- EVENTS ---
    process_btn.click(
        fn=upload_and_process,
        inputs=[pdf_upload],
        outputs=[status_box, question_box]
    )
    send_btn.click(
        fn=chat_response,
        inputs=[question_box, chatbot],
        outputs=[chatbot, question_box]
    )
    question_box.submit(
        fn=chat_response,
        inputs=[question_box, chatbot],
        outputs=[chatbot, question_box]
    )
    clear_btn.click(
        fn=clear_all,
        outputs=[chatbot, status_box, question_box]
    )

app.launch()