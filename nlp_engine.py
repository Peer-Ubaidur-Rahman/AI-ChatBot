import json
import os
import re
import string
import nltk
from dotenv import load_dotenv
from groq import Groq
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"), override=True)


def ensure_nltk_data() -> None:
    """Download required NLTK corpora quietly if not already present."""
    resources = [
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("corpora/stopwords", "stopwords"),
        ("corpora/wordnet", "wordnet"),
        ("corpora/omw-1.4", "omw-1.4"),
    ]
    for path, package in resources:
        try:
            nltk.data.find(path)
        except LookupError:
            nltk.download(package, quiet=True)


class FAQChatbotEngine:
    def __init__(self, faq_path: str, threshold: float = 0.35):
        ensure_nltk_data()
        self.faq_path = faq_path
        self.threshold = threshold
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words("english"))
        self.stop_words -= {"how", "what", "where", "when", "why", "who", "which", "can"}

        api_key = os.getenv("GROQ_API_KEY", "").strip()
        self.groq_client = Groq(api_key=api_key) if api_key and not api_key.startswith("gsk_your_") else None

        self.faqs = self._load_faqs()
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self._fit_model()

    def _load_faqs(self) -> list[dict]:
        if not os.path.exists(self.faq_path):
            raise FileNotFoundError(f"FAQ dataset not found at {self.faq_path}")
        with open(self.faq_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def preprocess(self, text: str) -> str:
        """Lowercase, remove punctuation, tokenize, remove stopwords, and lemmatize."""
        text = text.lower().strip()
        text = re.sub(f"[{re.escape(string.punctuation)}]", " ", text)
        tokens = word_tokenize(text)
        cleaned_tokens = [
            self.lemmatizer.lemmatize(tok)
            for tok in tokens
            if tok.isalnum() and tok not in self.stop_words
        ]
        return " ".join(cleaned_tokens)

    def _fit_model(self) -> None:
        corpus = [
            self.preprocess(f"{item['category']} {item['question']}")
            for item in self.faqs
        ]
        self.faq_matrix = self.vectorizer.fit_transform(corpus)

    def _ask_groq_fallback(self, user_query: str) -> str | None:
        """Use Groq LLM to answer out-of-scope or general questions concisely."""
        if not self.groq_client:
            return None

        faq_context = "\n".join(
            f"- Q: {item['question']} | A: {item['answer']}" for item in self.faqs
        )
        system_prompt = (
            "You are a helpful AI assistant inside the CodeAlpha FAQ Chatbot. "
            "If the user's question relates to CodeAlpha internships, use the knowledge base below. "
            "If it is a general knowledge, coding, or conversational question, answer it concisely, "
            "helpfully, and politely in 2-4 sentences.\n\n"
            f"CodeAlpha Knowledge Base:\n{faq_context}"
        )

        # Active Groq models on free/developer tier
        candidate_models = ["openai/gpt-oss-20b", "qwen/qwen3.8-27b"]
        for model_id in candidate_models:
            try:
                completion = self.groq_client.chat.completions.create(
                    model=model_id,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_query},
                    ],
                    temperature=0.5,
                    max_tokens=250,
                )
                return completion.choices[0].message.content.strip()
            except Exception as exc:
                print(f"[Groq Warning] Model {model_id} failed: {exc}")
        return None

    def get_response(self, user_query: str) -> dict:
        processed_query = self.preprocess(user_query)
        best_idx = 0
        best_score = 0.0

        if processed_query:
            query_vec = self.vectorizer.transform([processed_query])
            similarities = cosine_similarity(query_vec, self.faq_matrix).flatten()
            best_idx = int(similarities.argmax())
            best_score = float(similarities[best_idx])

        # 1. Direct NLP Cosine Similarity Match (Primary Engine)
        if best_score >= self.threshold:
            matched_faq = self.faqs[best_idx]
            return {
                "answer": matched_faq["answer"],
                "matched_question": matched_faq["question"],
                "category": f"FAQ • {matched_faq['category']}",
                "confidence": round(best_score, 3),
                "suggestions": [],
            }

        # 2. Groq AI Fallback for low-similarity / general queries
        llm_reply = self._ask_groq_fallback(user_query)
        if llm_reply:
            return {
                "answer": llm_reply,
                "matched_question": "AI Assistant Fallback",
                "category": "Groq AI • General",
                "confidence": round(best_score, 3),
                "suggestions": [],
            }

        # 3. Offline Fallback if no GROQ_API_KEY is configured or call failed
        return {
            "answer": (
                "I couldn't find an exact FAQ match for that. "
                "Try one of the suggested questions below, or check your GROQ_API_KEY in .env!"
            ),
            "matched_question": None,
            "category": "Low Confidence",
            "confidence": round(best_score, 3),
            "suggestions": self.get_sample_questions(3),
        }

    def get_sample_questions(self, limit: int = 5) -> list[str]:
        return [item["question"] for item in self.faqs[:limit]]