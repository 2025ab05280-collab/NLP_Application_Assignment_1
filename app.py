import re
from functools import lru_cache
from difflib import SequenceMatcher
from flask import Flask, request, jsonify, render_template
from highlight import highlight_changes

app = Flask(__name__)

@lru_cache(maxsize=1)
def model():
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    name = 'vennify/t5-base-grammar-correction'
    return AutoTokenizer.from_pretrained(name), AutoModelForSeq2SeqLM.from_pretrained(name).eval()

def t5(s):
    import torch
    tok, net = model()
    inputs = tok('grammar: ' + s, return_tensors='pt', truncation=True, max_length=512)
    with torch.inference_mode():
        out = net.generate(**inputs, max_new_tokens=256, num_beams=4)
    return tok.decode(out[0], skip_special_tokens=True)

def sentences(text):
    import nltk
    from nltk.tokenize import PunktTokenizer
    try:
        nltk.data.find('tokenizers/punkt_tab/english/')
    except LookupError:
        if not nltk.download('punkt_tab', quiet=True):
            raise RuntimeError('Could not download sentence tokenizer data.')
    return PunktTokenizer('english').tokenize(text.strip())

def classify_edit(source, start, incorrect, suggestion):
    old, new = incorrect.lower().strip(), suggestion.lower().strip()
    articles = {'a', 'an', 'the'}
    prepositions = {'in', 'on', 'at', 'to', 'for', 'of', 'with', 'from', 'about', 'by', 'into', 'over', 'under'}
    if (old in articles or new in articles) and (not old or old in articles) and (not new or new in articles):
        return 'Articles'
    if (old in prepositions or new in prepositions) and (not old or old in prepositions) and (not new or new in prepositions):
        return 'Prepositions'
    previous = re.findall(r"\b\w+\b", source[:start].lower())
    pronoun = previous[-1] if previous else ''
    agreement_pairs = {frozenset(pair) for pair in [('is', 'are'), ('was', 'were'), ('has', 'have'), ('does', 'do'), ('am', 'is'), ('am', 'are')]}
    if frozenset((old, new)) in agreement_pairs:
        return 'Subject–verb agreement'
    if pronoun in {'i', 'you', 'he', 'she', 'it', 'we', 'they'} and old.isalpha() and new.isalpha():
        irregular = {frozenset(pair) for pair in [('go', 'went'), ('see', 'saw'), ('eat', 'ate'), ('come', 'came'), ('take', 'took'), ('write', 'wrote'), ('run', 'ran'), ('give', 'gave'), ('do', 'did'), ('have', 'had'), ('say', 'said'), ('make', 'made')]}
        if frozenset((old, new)) in irregular:
            return 'Verb tense'
        if new in {old + 's', old + 'es', old[:-1] + 'ies' if old.endswith('y') else ''} or old in {new + 's', new + 'es', new[:-1] + 'ies' if new.endswith('y') else ''}:
            return 'Subject–verb agreement'
        if new in {old + 'ed', old + 'd' if old.endswith('e') else ''} or old in {new + 'ed', new + 'd' if new.endswith('e') else ''}:
            return 'Verb tense'
    return 'Unclassified'

def correct(s, mode='t5'):
    result = t5(s)
    original = list(re.finditer(r'\w+|[^\w\s]', s))
    corrected = list(re.finditer(r'\w+|[^\w\s]', result))
    a = [m.group() for m in original]
    b = [m.group() for m in corrected]
    errors = []
    for op, i, j, k, l in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        start = original[i].start() if i < len(original) else len(s)
        end = original[j-1].end() if j > i else start
        suggestion = result[corrected[k].start():corrected[l-1].end()] if l > k else ''
        category = classify_edit(s, start, s[start:end], suggestion)
        errors.append(dict(start=start, end=end, incorrect=s[start:end], suggestion=suggestion,
                           category=category, explanation='Heuristic classification of a T5 suggestion; review in context.', rule='T5'))
    original_html, corrected_html = highlight_changes(s, result)
    return dict(original=s, corrected=result, errors=errors, original_html=original_html, corrected_html=corrected_html,
                error_category=', '.join(sorted({e['category'] for e in errors})) if errors else 'No change proposed')

@app.get('/')
def index():
    return render_template('index.html')

@app.post('/correct')
def api():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get('text'), str) or not data['text'].strip() or len(data['text']) > 5000:
        return jsonify(error='Enter 1–5000 characters of text.'), 400
    try:
        return jsonify(results=[correct(s) for s in sentences(data['text'])])
    except Exception:
        app.logger.exception('Correction failed')
        return jsonify(error='NLP engine unavailable. Check installation and server logs.'), 503

if __name__ == '__main__':
    app.run(port=5000)
