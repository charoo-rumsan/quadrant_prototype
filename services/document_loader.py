import pandas as pd
from PyPDF2 import PdfReader
import tempfile

async def load_file(file):
    filename = file.filename.lower()
    content = ""
    
    if filename.endswith(".pdf"):
        # Save temporarily
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name
        reader = PdfReader(tmp_path)
        for page in reader.pages:
            content += page.extract_text() + "\n"
    elif filename.endswith(".csv"):
        df = pd.read_csv(file.file)
        content = df.to_csv(index=False)
    elif filename.endswith(".xlsx") or filename.endswith(".xls"):
        df = pd.read_excel(file.file)
        content = df.to_csv(index=False)
    else:
        content = (await file.read()).decode("utf-8")
    
    return content
