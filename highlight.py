import html
import re
from difflib import SequenceMatcher


def highlight_changes(original, corrected):
    tokens = [list(re.finditer(r'\w+|[^\w\s]', text)) for text in (original, corrected)]
    spans = [[], []]
    words = [[match.group() for match in matches] for matches in tokens]
    for op, i, j, k, l in SequenceMatcher(None, *words, autojunk=False).get_opcodes():
        if op in ('replace', 'delete'):
            spans[0].append((tokens[0][i].start(), tokens[0][j-1].end(), 'modified' if op == 'replace' else 'removed'))
        if op in ('replace', 'insert'):
            spans[1].append((tokens[1][k].start(), tokens[1][l-1].end(), 'modified' if op == 'replace' else 'inserted'))

    def render(text, changes):
        parts = []
        pos = 0
        for start, end, kind in changes:
            parts.append(html.escape(text[pos:start]))
            parts.append(f'<span class="{kind}">{html.escape(text[start:end])}</span>')
            pos = end
        parts.append(html.escape(text[pos:]))
        return ''.join(parts)

    return render(original, spans[0]), render(corrected, spans[1])
