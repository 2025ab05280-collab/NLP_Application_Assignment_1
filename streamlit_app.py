import streamlit as st
from app import correct, sentences
from highlight import highlight_changes

st.set_page_config(page_title='Grammar Lab', page_icon='✍️', layout='centered')
st.markdown('''<style>
.inserted { background: #b8edc6; color: #12351c; }
.removed { background: #ffc4c4; color: #571919; text-decoration: line-through; }
.modified { background: #ffe492; color: #493500; }
.comparison-text { white-space: pre-wrap; overflow-wrap: anywhere; }
.inserted, .removed, .modified { border-radius: 3px; padding: 1px 3px; }
</style>''', unsafe_allow_html=True)
st.title('Grammar Lab')
st.write('Check a sentence or a paragraph, then review each suggested edit.')
st.caption('Suggestions come from a pretrained model and can change meaning or alter correct text.')

def clear():
    st.session_state.input_text = ''
    st.session_state.pop('results', None)

text = st.text_area('Your text', key='input_text', max_chars=5000,
                    placeholder='For example: She go to college every day.', height=160)
check_col, clear_col, _ = st.columns([2, 1, 4])
check = check_col.button('Check grammar', type='primary', use_container_width=True)
clear_col.button('Clear', on_click=clear, use_container_width=True)

if check:
    st.session_state.pop('results', None)
    if not text.strip():
        st.warning('Enter some text to check.')
    else:
        try:
            with st.spinner('Checking grammar. The first run may take longer…'):
                st.session_state.results = [correct(s) for s in sentences(text)]
        except Exception as exc:
            st.error(f'Could not check this text: {exc}')

if 'results' in st.session_state:
    results = st.session_state.results
    st.divider()
    st.subheader('Results')
    st.caption('A suggestion is a model-proposed change, not a confirmed error.')
    for i, result in enumerate(results, 1):
        label = f"Sentence {i} · {'Suggestions to review' if result['errors'] else 'No changes proposed'}"
        with st.expander(label, expanded=len(results) == 1):
            left, right = st.columns(2)
            left.markdown('**Original**')
            right.markdown('**Suggested correction**')
            original_html, corrected_html = highlight_changes(result['original'], result['corrected'])
            left.html(f'<div class="comparison-text">{original_html}</div>')
            right.html(f'<div class="comparison-text">{corrected_html}</div>')
            if result['errors']:
                st.markdown('<span class="inserted">Inserted</span> &nbsp; <span class="removed">Removed</span> &nbsp; <span class="modified">Modified</span>', unsafe_allow_html=True)
                st.markdown('**Edits**')
                st.table([{'Original': e['incorrect'] or '(insertion)',
                           'Suggestion': e['suggestion'] or '(deletion)',
                           'Category': e['category']} for e in result['errors']])
                st.caption('Categories are approximate rule-based labels; review them in context. Unmatched edits remain unclassified.')
