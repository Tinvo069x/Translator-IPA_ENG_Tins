import streamlit as st
from deep_translator import GoogleTranslator
from gtts import gTTS
import base64
import io
import eng_to_ipa as ipa
import unicodedata
import re
import pandas as pd
from docx import Document

# Load common words
def load_common_words(filepath="top_5000_words.txt"):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return set(line.strip().lower() for line in f if line.strip())
    except:
        return set()

COMMON_WORDS = load_common_words()

# Remove accents
def remove_accents(text):
    return ''.join(c for c in unicodedata.normalize('NFD', text)
                   if unicodedata.category(c) != 'Mn')

# Translate
def translate_text(text, direction):
    lang_map = {
        "vi-en": ("vi", "en"),
        "en-vi": ("en", "vi"),
        "vi-zh": ("vi", "zh-CN"),
        "zh-vi": ("zh-CN", "vi")
    }
    source, target = lang_map.get(direction, ("vi", "en"))
    if not text.strip():
        return "", ""
    translated = GoogleTranslator(source=source, target=target).translate(text)
    ipa_text = ""
    if target == "en":
        ipa_text = ipa.convert(translated)
    return translated, ipa_text

# Highlight common words in English
def highlight_common_words(sentence):
    words = sentence.split()
    highlighted = []
    for word in words:
        w_clean = word.strip(".,!?;:\"'()[]").lower()
        if w_clean in COMMON_WORDS:
            highlighted.append(f"**:red[{word}]**")
        else:
            highlighted.append(word)
    return " ".join(highlighted)

# Export DOCX
def export_docx(input_text, output_text):
    doc = Document()
    doc.add_heading("Translation Result", 0)
    doc.add_paragraph("📝 Original Text:")
    doc.add_paragraph(input_text)
    doc.add_paragraph("🌐 Translated Text:")
    doc.add_paragraph(output_text)
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

# Export MP3
def export_mp3(text, lang):
    buffer = io.BytesIO()
    tts = gTTS(text=text, lang=lang)
    tts.write_to_fp(buffer)
    buffer.seek(0)
    return buffer

# ==================== Streamlit UI ====================

st.set_page_config(page_title="🌐 Translator", layout="wide")
st.title("🌐 Translator: 🇻🇳 ➜ 🌐 + Voice + IPA + Export")

# Input
input_text = st.text_area("✍️ Input Text:", height=120)

col1, col2 = st.columns(2)
with col1:
    direction = st.selectbox("🌍 Direction", ["vi-en", "en-vi", "vi-zh", "zh-vi"], index=0)
with col2:
    auto_translate = st.checkbox("⚡ Auto Translate", value=True)

do_translate = auto_translate or st.button("Manual Translate")

translated_text, ipa_text = "", ""
if do_translate and input_text:
    translated_text, ipa_text = translate_text(input_text, direction)

    # Output
    st.subheader("🌐 Translated Output")
    if direction.endswith("en"):
        st.markdown(highlight_common_words(translated_text))
    else:
        st.text_area("Result:", translated_text, height=100)

    # IPA
    if ipa_text:
        st.subheader("🔤 IPA Pronunciation")
        st.code(ipa_text, language="")

    # Copy
    st.code(translated_text, language="")

    # Export
    st.subheader("💾 Export Options")
    colx, coly = st.columns(2)

    with colx:
        # Export DOCX
        docx_file = export_docx(input_text, translated_text)
        st.download_button("📝 Export Word", docx_file, file_name="translation.docx")

    with coly:
        # Export MP3
        lang = direction.split("-")[1]
        mp3_file = export_mp3(input_text + ". " + translated_text, lang)
        st.download_button("🔊 Export MP3", mp3_file, file_name="translation.mp3", mime="audio/mp3")

