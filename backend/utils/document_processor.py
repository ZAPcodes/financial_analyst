"""
Document Processor — handles PDF, CSV, Excel extraction using PyMuPDF and Pandas.
"""
import os
import io
import fitz  # PyMuPDF
import pandas as pd
from typing import Union


def extract_text_from_pdf(file_path: str) -> dict:
    """Extract text and table-like content from PDF pages."""
    doc = fitz.open(file_path)
    pages_text = []
    full_text = ""

    for page_num, page in enumerate(doc):
        text = page.get_text("text")
        pages_text.append({"page": page_num + 1, "content": text.strip()})
        full_text += text + "\n"

    doc.close()
    return {
        "type": "pdf",
        "pages": len(pages_text),
        "pages_content": pages_text,
        "full_text": full_text.strip(),
        "raw_tables": [],
    }


def extract_from_csv(file_path: str) -> dict:
    """Parse CSV into structured data and text representation."""
    df = pd.read_csv(file_path)
    return _process_dataframe(df, "csv")


def extract_from_excel(file_path: str) -> dict:
    """Parse Excel (possibly multi-sheet) into structured data."""
    sheets = pd.read_excel(file_path, sheet_name=None)
    all_data = {}
    combined_text = ""
    all_tables = []

    for sheet_name, df in sheets.items():
        sheet_data = _process_dataframe(df, "excel")
        all_data[sheet_name] = sheet_data
        combined_text += f"\n=== Sheet: {sheet_name} ===\n{sheet_data['text_representation']}\n"
        all_tables.append({"sheet": sheet_name, "data": df.to_dict(orient="records")})

    return {
        "type": "excel",
        "sheets": list(sheets.keys()),
        "sheet_data": all_data,
        "full_text": combined_text.strip(),
        "raw_tables": all_tables,
    }


def _process_dataframe(df: pd.DataFrame, source_type: str) -> dict:
    """Convert a DataFrame to structured representation."""
    # Clean column names
    df.columns = [str(c).strip() for c in df.columns]

    # Detect numeric columns
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()

    stats = {}
    for col in numeric_cols:
        stats[col] = {
            "min": float(df[col].min()),
            "max": float(df[col].max()),
            "mean": float(df[col].mean()),
            "sum": float(df[col].sum()),
        }

    text_repr = df.to_string(index=False, max_rows=100)

    return {
        "type": source_type,
        "columns": df.columns.tolist(),
        "row_count": len(df),
        "numeric_columns": numeric_cols,
        "column_stats": stats,
        "text_representation": text_repr,
        "raw_records": df.head(200).fillna("").to_dict(orient="records"),
    }


def process_document(file_path: str, file_type: str) -> dict:
    """Main entry point — dispatch to correct parser."""
    if file_type == ".pdf":
        return extract_text_from_pdf(file_path)
    elif file_type == ".csv":
        return extract_from_csv(file_path)
    elif file_type in [".xlsx", ".xls"]:
        return extract_from_excel(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_type}")


def get_text_chunks(parsed_data: dict, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    """Split full_text into overlapping chunks for vector embedding."""
    text = parsed_data.get("full_text", "")
    if not text:
        # For spreadsheet data, use text_representation if available
        if "sheet_data" in parsed_data:
            for sheet in parsed_data["sheet_data"].values():
                text += sheet.get("text_representation", "") + "\n\n"
        elif "text_representation" in parsed_data:
            text = parsed_data["text_representation"]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return [c for c in chunks if c.strip()]
