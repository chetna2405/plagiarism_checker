import os
from sentence_transformers import SentenceTransformer, util
import nltk
from nltk.tokenize.punkt import PunktSentenceTokenizer, PunktParameters

# -----------------------------
# Force local NLTK punkt setup
# -----------------------------
nltk_data_dir = os.path.join(os.getcwd(), "nltk_data")
os.makedirs(nltk_data_dir, exist_ok=True)

# Download punkt manually if missing
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', download_dir=nltk_data_dir)

# Load the tokenizer explicitly
punkt_path = os.path.join(nltk_data_dir, 'tokenizers', 'punkt', 'english.pickle')
if os.path.exists(punkt_path):
    tokenizer = PunktSentenceTokenizer(PunktParameters())
else:
    # fallback to NLTK default if somehow not found
    tokenizer = PunktSentenceTokenizer()

# -----------------------------
# Load Sentence Transformer Model
# -----------------------------
model = SentenceTransformer('all-MiniLM-L6-v2')  # fast & accurate

# -----------------------------
# Helper function: chunking large lists
# -----------------------------
def chunk_list(lst, chunk_size=50):
    for i in range(0, len(lst), chunk_size):
        yield lst[i:i + chunk_size]

# -----------------------------
# Main Plagiarism Checking Function
# -----------------------------
def check_plagiarism(text_to_check, reference_texts, threshold=0.75, chunk_size=50):
    # Use our explicit tokenizer instead of sent_tokenize
    sentences_to_check = tokenizer.tokenize(text_to_check)
    results = []

    # Precompute embeddings for reference texts
    reference_embeddings = []
    reference_sentences = []

    for ref_text in reference_texts:
        ref_sents = tokenizer.tokenize(ref_text)
        reference_sentences.append(ref_sents)
        ref_emb = model.encode(ref_sents, convert_to_tensor=True)
        reference_embeddings.append(ref_emb)

    # Process submission in chunks
    for chunk in chunk_list(sentences_to_check, chunk_size):
        chunk_embeddings = model.encode(chunk, convert_to_tensor=True)

        for ref_id, ref_emb in enumerate(reference_embeddings):
            sim_matrix = util.cos_sim(chunk_embeddings, ref_emb)

            for i, row in enumerate(sim_matrix):
                for j, score in enumerate(row):
                    if score >= threshold:
                        results.append({
                            "submission_sentence": chunk[i],
                            "reference_sentence": reference_sentences[ref_id][j],
                            "similarity": float(score),
                            "reference_id": ref_id
                        })
    return results
