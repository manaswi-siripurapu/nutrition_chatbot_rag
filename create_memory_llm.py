import pandas as pd

from sentence_transformers import SentenceTransformer
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader, CSVLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_classic.schema import Document
from dotenv import load_dotenv

load_dotenv()


#step1 load raw files
# DATA_PATH='data/'
pdf_loader =  DirectoryLoader(
    "data/pdf/",
    glob=["*.pdf"],
    loader_cls=PyPDFLoader,
    show_progress=True
)
pdf_docs = pdf_loader.load()

csv_loader = DirectoryLoader(
    "data/csv/",
    glob = ["*.csv"],
    loader_cls= CSVLoader,
    show_progress=True
)
csv_docs = csv_loader.load()


#step2 split the files into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size = 800,
    chunk_overlap = 150
)
pdf_docs = splitter.split_documents(pdf_docs)

csv_documents = []
df = pd.read_csv("data\csv\usda_compact.csv")

for idx,row in df.iterrows():
    text = row.to_string()
    doc = Document(
        page_content= text,
        metadata={
            "fdc_id": row["fdcId"],
            "food_name": row["description"],
            "category": row["category_desc"],
            "row_index": idx,
        }
    )
    csv_documents.append(doc)

csv_docs = csv_documents
csv_docs = splitter.split_documents(csv_docs)


documents = pdf_docs + csv_docs

#step3 create vector embeddings
embeding_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
embedding = embeding_model.encode(documents)


#step4 store the embeddings into faiss db

