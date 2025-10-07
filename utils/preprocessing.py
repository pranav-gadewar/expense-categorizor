# preprocessing.py

import re
import pandas as pd

def clean_text(text):
    """
    Clean transaction description text.
    """
    text = str(text).lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def preprocess_dataframe(df, text_column='Description'):
    """
    Clean the entire DataFrame text column.
    """
    df[text_column] = df[text_column].astype(str).apply(clean_text)
    return df

# CORRECTED FUNCTION: Added 'encoding' parameter
def load_and_clean_csv(file_path, encoding='utf-8'):
    """
    Load a CSV and clean its Description column.
    """
    df = pd.read_csv(file_path, encoding=encoding)
    if 'Description' not in df.columns:
        raise ValueError("CSV must contain a 'Description' column")
    df = preprocess_dataframe(df, 'Description')
    return df