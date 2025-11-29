import os
import time
from pathlib import Path
from dotenv import load_dotenv
from tqdm.auto import tqdm
from pinecone import Pinecone, ServerlessSpec
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENV=os.getenv("PINECONE_ENV")
PINECONE_INDEX_NAME=os.getenv("PINECONE_INDEX_NAME")

UPLOAD_DIR = Path(__file__).parent.parent.parent / "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Initialize Pinecone client
pinecone = Pinecone(api_key=PINECONE_API_KEY)
spec=ServerlessSpec(cloud="aws", region=PINECONE_ENV)
existing_indexes = [i['name'] for i in pinecone.list_indexes()]

if PINECONE_INDEX_NAME not in existing_indexes:
    pinecone.create_index(
        name=PINECONE_INDEX_NAME,
        dimension=384,
        metric="cosine",
        spec=spec
    )

    while not pinecone.describe_index(PINECONE_INDEX_NAME).status['ready']:
        time.sleep(1)

index= pinecone.Index(PINECONE_INDEX_NAME)

# load, split, embed and upload documents
def load_vectorstore(uploaded_files):
    embed_model = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    file_paths = []

    for file in uploaded_files:
        saved_path = Path(UPLOAD_DIR) / file.filename

        with open(saved_path, "wb") as f:
            f.write(file.file.read())
        file_paths.append(saved_path)

    for file_path in file_paths:
        loader = PyPDFLoader(str(file_path))
        documents = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100
        )

        chunks = splitter.split_documents(documents)

        text = [chunk.page_content for chunk in chunks]
        metadata = [chunk.metadata for chunk in chunks]
        ids = [f"{Path(file_path).stem}_{i}" for i in range(len(chunks))] 

        print(f"Embedding chunks")
        embedding = embed_model.embed_documents(text)

        print("Upserting to Pinecone...")
        with tqdm(total=len(embedding), desc="Uploading chunks to Pinecone") as pbar:
            index.upsert(vectors=zip(ids, embedding, metadata))
            pbar.update(len(embedding))
        
        print((f"Upload completed for {file_path}"))
