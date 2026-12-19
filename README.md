# CodeAlpha_FAQChatbot

**Task 2 — CodeAlpha Artificial Intelligence Internship**

A **Hybrid NLP + LLM FAQ Chatbot** built with **Python**, **FastAPI**, **NLTK**, **Scikit-Learn**, and **Groq API**. It uses **NLTK preprocessing** and **TF-IDF Cosine Similarity** as its primary intent-matching engine, and automatically routes low-confidence or general out-of-scope queries to **Groq (`llama-3.1-8b-instant`)**.

---

## Features

- **NLP Text Preprocessing (NLTK):** Lowercasing, punctuation removal, word tokenization, smart stopword filtering, and WordNet lemmatization.
- **Semantic Similarity Matching (Scikit-Learn):** Vectorizes curated FAQs with unigram/bigram `TfidfVectorizer` and computes `cosine_similarity` scores.
- **Hybrid Groq AI Fallback:** When similarity falls below `35%`, queries automatically route to Groq's fast LLM API so users get helpful answers even for general questions.
- **Interactive Chat UI:** Two-column dark-mode interface displaying live engine status, similarity confidence percentages, and clickable prompt suggestions.

---

## Folder Structure

```text
CodeAlpha_FAQChatbot/
├── main.py              # FastAPI server & /api/chat, /api/faqs endpoints
├── nlp_engine.py        # Hybrid NLTK + TF-IDF Cosine Similarity + Groq LLM engine
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variable template for GROQ_API_KEY
├── .gitignore           # Excludes .env and venv/ from Git
├── README.md            # Project documentation
├── data/
│   └── faqs.json        # 14 curated CodeAlpha Internship FAQs
└── static/
    ├── index.html       # Chat interface layout
    ├── styles.css       # Responsive dark-mode styling
    └── app.js           # Frontend chat logic & engine status indicator
```

---

## Setup & Installation (Windows PowerShell)

1. **Create and activate a virtual environment:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure your Groq API Key (for general AI fallback):**
   Copy `.env.example` to `.env` and paste your key:
   ```powershell
   copy .env.example .env
   ```
   Edit `.env`:
   ```env
   GROQ_API_KEY=gsk_your_actual_groq_api_key_here
   ```

4. **Run the FastAPI server:**
   ```powershell
   uvicorn main:app --reload
   ```

5. **Open in your browser:**
   Navigate to `http://127.0.0.1:8000`
