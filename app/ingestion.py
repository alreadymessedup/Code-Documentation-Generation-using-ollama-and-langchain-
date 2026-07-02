import os
from pathlib import Path
from langchain.text_splitter import Language, RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma

CHROMA_PATH = "data/chroma_db"

EXCLUDE_DIRS = {
    'venv', '__pycache__', '.git', 'node_modules', '.env',
    'dist', 'build', 'chroma_db', '.next', 'coverage', '.cache'
}

# Map file extensions to LangChain Language splitters
LANGUAGE_MAP = {
    # Python
    '.py':    Language.PYTHON,
    # JavaScript / TypeScript
    '.js':    Language.JS,
    '.jsx':   Language.JS,
    '.ts':    Language.JS,
    '.tsx':   Language.JS,
    # Web
    '.html':  Language.HTML,
    '.css':   None,           # no language splitter, use plain text
    # Other
    '.java':  Language.JAVA,
    '.cpp':   Language.CPP,
    '.c':     Language.C,
    '.go':    Language.GO,
    '.rs':    Language.RUST,
    '.rb':    Language.RUBY,
    '.md':    Language.MARKDOWN,
    '.sol':   Language.SOL,
}

def get_splitter(language):
    """Return the right splitter for a given language."""
    if language is None:
        # Plain text fallback for CSS and others
        return RecursiveCharacterTextSplitter(
            chunk_size=1500,
            chunk_overlap=150,
        )
    return RecursiveCharacterTextSplitter.from_language(
        language=language,
        chunk_size=1500,
        chunk_overlap=150,
    )

def ingest_codebase(repo_path: str):

    all_docs = []
    skipped = 0
    lang_counts = {}  # track how many files per language

    # Walk all files
    for file_path in Path(repo_path).rglob("*"):

        # Skip directories
        if not file_path.is_file():
            continue

        # Skip excluded folders
        if any(part in EXCLUDE_DIRS for part in file_path.parts):
            continue

        # Skip unsupported extensions
        ext = file_path.suffix.lower()
        if ext not in LANGUAGE_MAP:
            continue

        try:
            text = file_path.read_text(encoding="utf-8", errors="ignore")
            if not text.strip():
                continue  # skip empty files

            lang = LANGUAGE_MAP[ext]
            all_docs.append(Document(
                page_content=text,
                metadata={
                    "source":    str(file_path),
                    "file":      file_path.name,
                    "extension": ext,
                    "language":  lang.value if lang else "text",
                }
            ))

            # Count per extension for logging
            lang_counts[ext] = lang_counts.get(ext, 0) + 1

        except Exception as e:
            print(f"Skipping {file_path}: {e}")
            skipped += 1

    print(f"\nLoaded {len(all_docs)} files (skipped {skipped})")
    print("Breakdown:", lang_counts)

    if not all_docs:
        raise ValueError("No supported files found. Check your path.")

    # Split each doc with the right splitter for its language
    all_chunks = []
    for doc in all_docs:
        ext = doc.metadata["extension"]
        splitter = get_splitter(LANGUAGE_MAP[ext])
        chunks = splitter.split_documents([doc])
        all_chunks.extend(chunks)

    print(f"Split into {len(all_chunks)} chunks")

    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    vectorstore = Chroma.from_documents(
        documents=all_chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PATH,
    )
    print(f"Done — indexed {len(all_chunks)} chunks from {len(all_docs)} files.")
    return vectorstore