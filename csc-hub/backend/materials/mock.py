"""Demo-mode "AI": simple text heuristics so the whole feature works with no API key.

Quality is deliberately basic (it rearranges sentences from the material).
Set AI_PROVIDER=gemini or claude for real explanations and questions.
"""
import random
import re
from collections import Counter

STOP = set('''the and for with that this these those from have has had been being were was are not but can could may might will
would should shall into than then which who whom whose their there they them our you your his her its also such more most other some
any each many much very over under between within without about after before during through using used use based when while where
what why how all one two three four five'''.split())


def _sentences(text, lo=45, hi=240):
    flat = re.sub(r'\s+', ' ', text)
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9])', flat)
    return [s.strip() for s in parts if lo <= len(s.strip()) <= hi]


def _words(text):
    return set(re.findall(r'[a-z]{4,}', text.lower())) - STOP


def key_terms(text, n=12):
    words = re.findall(r'[A-Za-z][A-Za-z\-]{4,}', text)
    counts = Counter(w.lower() for w in words if w.lower() not in STOP)
    return [w for w, _ in counts.most_common(n)]


def _has(term, sentence):
    return re.search(rf'\b{re.escape(term)}\b', sentence, re.I)


def insight(kind, level, text):
    sents = _sentences(text) or [re.sub(r'\s+', ' ', text)[:240]]
    terms = key_terms(text)
    if kind == 'summary':
        bullets = '\n'.join(f'- {s}' for s in sents[1:7])
        return {'text': f'**Overview.** {sents[0]}\n\n{bullets}'.strip()}
    if kind == 'key_terms':
        out = []
        for t in terms[:12]:
            d = next((s for s in sents if _has(t, s)), None)
            if d:
                out.append({'term': t.capitalize(), 'definition': d})
        return {'terms': out[:10]}
    heads = {'simple': ('The big picture', 'In plain words'),
             'detailed': ('Overview', 'Key ideas'),
             'exam': ('What examiners look for', 'Points to memorise')}
    h1, h2 = heads.get(level, heads['detailed'])
    body = f"## {h1}\n{' '.join(sents[:2])}\n\n## {h2}\n" + '\n'.join(f'- {s}' for s in sents[2:8])
    if terms:
        body += '\n\n## Key terms to know\n' + ', '.join(f'**{t}**' for t in terms[:8])
    return {'text': body}


def ask(question, text):
    q = _words(question)
    scored = [(len(q & _words(s)), s) for s in _sentences(text, 30, 300)]
    best = [s for n, s in sorted(scored, key=lambda x: -x[0])[:3] if n > 0]
    if not best:
        return "I couldn't find anything about that in this material."
    return 'From your material:\n\n' + '\n'.join(f'- {s}' for s in best)


def generate(text, counts):
    rnd = random.Random()
    sents = _sentences(text)
    terms = key_terms(text, 20)
    out = []

    # multiple choice: blank out a key term
    pool = []
    for s in sents:
        for t in terms:
            m = _has(t, s)
            if m:
                pool.append((s, m.group(0)))
                break
    rnd.shuffle(pool)
    for s, word in pool:
        if sum(1 for q in out if q['type'] == 'mcq') >= counts.get('mcq', 0):
            break
        cased = word.capitalize() if word[0].isupper() else word.lower()
        others = [t for t in terms if t.lower() != word.lower()]
        rnd.shuffle(others)
        opts = [cased] + [t.capitalize() if word[0].isupper() else t.lower() for t in others[:3]]
        if len({o.lower() for o in opts}) < 4:
            continue
        rnd.shuffle(opts)
        out.append({
            'type': 'mcq',
            'question': 'Fill in the blank: ' + re.sub(rf'\b{re.escape(word)}\b', '_____', s, flags=re.I),
            'options': opts, 'answer_index': opts.index(cased), 'explanation': s, 'difficulty': 'easy',
        })

    # theory: explain a key term
    for t in rnd.sample(terms[:10], min(counts.get('theory', 0), len(terms[:10]))):
        related = [s for s in sents if _has(t, s)][:3]
        if related:
            out.append({
                'type': 'theory', 'question': f'Explain "{t}" and its role in this topic.', 'marks': 5,
                'model_answer': ' '.join(related),
                'marking_scheme': '1 mark for a correct definition, 2 for explaining it with points from your notes, 2 for an example or application.',
                'difficulty': 'medium',
            })

    # scenario: apply two key terms
    for i in range(counts.get('scenario', 0)):
        if len(terms) < 2:
            break
        a, b = terms[(i * 2) % len(terms)], terms[(i * 2 + 1) % len(terms)]
        ra = next((s for s in sents if _has(a, s)), '')
        rb = next((s for s in sents if _has(b, s)), '')
        if not (ra and rb):
            continue
        out.append({
            'type': 'scenario', 'title': f'Applying {a} and {b}',
            'case': f'A project team is building a system where "{a}" and "{b}" both matter. They ask you, as the person who has studied this course, to advise them.',
            'parts': [
                {'question': f'Explain how "{a}" applies to the team\'s problem.', 'marks': 4, 'model_answer': ra,
                 'marking_scheme': '2 marks for a correct explanation, 2 for linking it to the team\'s situation.'},
                {'question': f'Explain how "{b}" applies to the team\'s problem.', 'marks': 4, 'model_answer': rb,
                 'marking_scheme': '2 marks for a correct explanation, 2 for linking it to the team\'s situation.'},
            ],
        })
    return out
