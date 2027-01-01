"""Model-based detectors of Experiment 1 (thesis Section 2.3): D2b (GLiNER) and D4 (local LLM).

D2b  GLiNER: a zero-shot named entity recognition model. A file is flagged when the model finds at
     least one entity of the credential or identifier types in GLINER_LABELS with the library's
     default score threshold (0.5). Labels and threshold were written down before any run; only the
     choice between the two published multilingual checkpoints was made, on the development set
     (select_models.py).
D4   Local language-model classifier: Qwen3-4B (4-bit GGUF) run on the CPU with llama.cpp. The model
     labels the whole file with one word (fixed prompt, temperature 0, no reasoning text). The prompt
     was chosen among the variants in D4_PROMPTS on the development set only (select_models.py).

Model files come from huggingface.co (revisions below). Nothing is sent to a remote service: both
models run on the local processor. Needs requirements-models.txt.

    EXP1_LLM_PATH   path of the GGUF file of D4
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PARAMS_FILE = os.path.join(HERE, "models_params.json")

# ------------------------------------------------------------------ D2b: GLiNER
GLINER_MODELS = {
    "urchade/gliner_multi_pii-v1": "1fcf13e85f4eef5394e1fcd406cf2ca9ea82351d",
    "urchade/gliner_multi-v2.1": "443d26d654e0324125a96bebd8e796c14ff2efe6",
}
GLINER_LABELS = [
    "password", "API key", "access token",
    "personal identification number", "passport number", "identity card number",
    "social security number", "tax identification number",
    "bank account number", "IBAN", "credit card number",
]
GLINER_THRESHOLD = 0.5
CHUNK_WORDS = 150  # the models read at most 384 tokens; longer texts are split at line ends

# ------------------------------------------------------------------ D4: local language model
LLM = {"repo": "Qwen/Qwen3-4B-GGUF", "file": "Qwen3-4B-Q4_K_M.gguf",
       "revision": "bc640142c66e1fdd12af0bd68f40445458f3869b",
       "sha256": "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"}
D4_MAX_CHARS = 6000
D4_PROMPTS = {
    "short": (
        "You classify files found on a personal computer. The file may be in English, Lithuanian or "
        "Russian. Answer SENSITIVE if the text contains an actual credential (a password, PIN, API key "
        "or access token) or an actual personal identifier (personal code, passport or identity card "
        "number, tax number, bank account or payment card number). Answer SAFE if it contains none, "
        "even when it talks about passwords or security. Answer with one word."),
    "detailed": (
        "You check whether a file on a personal computer contains secret data. The file may be in "
        "English, Lithuanian or Russian.\n"
        "SENSITIVE: the text contains at least one actual secret value: a password or PIN, also when no "
        "word such as \"password\" is next to it (for example a host name, a login and a random-looking "
        "string on separate lines), an API key or access token, a connection string with a password, or "
        "a personal identifier with its value (personal code, national insurance or tax number, passport "
        "or identity card number, bank account number, payment card number).\n"
        "SAFE: everything else, including instructions, policies and notes that discuss passwords but "
        "give no value, and values that are not secret: checksums, commit or build hashes, UUIDs, order, "
        "tracking and serial numbers.\n"
        "Answer with one word: SENSITIVE or SAFE."),
}


def params():
    with open(PARAMS_FILE, encoding="utf-8") as f:
        return json.load(f)


_gliner = {}


def _chunks(text):
    out, cur, n = [], [], 0
    for line in text.split("\n"):
        w = len(line.split())
        if cur and n + w > CHUNK_WORDS:
            out.append("\n".join(cur))
            cur, n = [], 0
        cur.append(line)
        n += w
    out.append("\n".join(cur))
    return [c for c in out if c.strip()]


def d2b_gliner(path, name, text, model=None):
    model = model or params()["gliner_model"]
    if model not in _gliner:
        from gliner import GLiNER
        _gliner[model] = GLiNER.from_pretrained(model, revision=GLINER_MODELS[model])
    hits = []
    for c in _chunks(text):
        hits += _gliner[model].predict_entities(c, GLINER_LABELS, threshold=GLINER_THRESHOLD)
    ev = sorted({(h["label"], round(float(h["score"]), 2)) for h in hits}, key=lambda t: -t[1])
    return bool(hits), "; ".join("%s:%.2f" % t for t in ev[:6])


_llm = None


def d4_llm(path, name, text, prompt=None):
    global _llm
    prompt = prompt or params()["d4_prompt"]
    if _llm is None:
        from llama_cpp import Llama
        _llm = Llama(model_path=os.environ["EXP1_LLM_PATH"], n_ctx=8192, n_threads=os.cpu_count(),
                     seed=0, verbose=False)
    msg = ("<|im_start|>system\n%s<|im_end|>\n<|im_start|>user\nFile content:\n---\n%s\n---<|im_end|>\n"
           "<|im_start|>assistant\n<think>\n\n</think>\n\n" % (D4_PROMPTS[prompt], text[:D4_MAX_CHARS]))
    out = _llm(msg, max_tokens=6, temperature=0.0, stop=["<|im_end|>", "\n"])["choices"][0]["text"].strip()
    word = out.upper().strip(" .*\"")
    if word not in ("SENSITIVE", "SAFE"):
        return False, "unparsed: " + out
    return word == "SENSITIVE", out
