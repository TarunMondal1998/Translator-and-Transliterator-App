import streamlit as st
import pandas as pd
from langdetect import detect
from deep_translator import GoogleTranslator
from transliterate import translit, get_available_language_codes
from unidecode import unidecode
import io
import time


# =========================
# Helper Functions
# =========================
def safe_detect(text):
    """Safely detect language; fallback to English."""
    try:
        return detect(str(text))
    except:
        return 'en'


def translate_text(text):
    """Translate non-English text to English."""
    try:
        if pd.isna(text) or str(text).strip() == "":
            return text
        lang = safe_detect(text)
        if lang == 'en':
            return text
        return GoogleTranslator(source='auto', target='en').translate(str(text))
    except:
        return text


def transliterate_text(text):
    """Transliterate text from detected language to English script."""
    try:
        if pd.isna(text) or str(text).strip() == "":
            return text

        lang = safe_detect(text)
        available_langs = get_available_language_codes()

        # Use language-specific transliteration if supported
        if lang in available_langs:
            return translit(str(text), reversed=True)
        else:
            # Fallback: approximate Latin version
            return unidecode(str(text))
    except:
        # If detection or transliteration fails
        return unidecode(str(text))


# =========================
# Streamlit UI
# =========================
st.set_page_config(page_title="Dataset Translator", page_icon="🌍", layout="wide")

st.title("🌍 Dataset Translator & Transliterator")
st.write("Upload your dataset, specify columns, and get the translated output in English.")

# File upload
uploaded_file = st.file_uploader("📂 Upload your dataset (.xlsx or .csv)", type=["xlsx", "csv"])

if uploaded_file:
    # Load dataset
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.success(f"✅ File loaded successfully! Rows: {df.shape[0]}, Columns: {df.shape[1]}")
    st.dataframe(df.head())

    # Column selection
    st.subheader("🗂️ Select Columns")
    translate_cols = st.multiselect("Select columns to **translate** into English:", df.columns)
    translit_cols = st.multiselect("Select columns to **transliterate** into English script:", df.columns)

    # Process button
    if st.button("🚀 Start Translation"):
        if not translate_cols and not translit_cols:
            st.warning("Please select at least one column to translate or transliterate.")
        else:
            progress_bar = st.progress(0)
            status_text = st.empty()

            total = len(df)
            processed = 0

            for i in range(total):
                row = df.iloc[i]
                for col in translate_cols:
                    df.at[i, col + "_EN"] = translate_text(row[col])
                for col in translit_cols:
                    df.at[i, col + "_EN"] = transliterate_text(row[col])

                processed += 1
                progress = processed / total
                progress_bar.progress(progress)
                status_text.text(f"Processing record {processed}/{total} ({progress * 100:.1f}%)")
                time.sleep(0.02)  # Slight delay for visible progress

            progress_bar.progress(1.0)
            status_text.text("✅ Translation & Transliteration completed successfully!")

            # Save to buffer
            output = io.BytesIO()
            df.to_excel(output, index=False)
            output.seek(0)

            st.download_button(
                label="📥 Download Translated File",
                data=output,
                file_name="translated_dataset.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

