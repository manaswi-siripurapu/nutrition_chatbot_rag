# Nutrition Chatbot RAG

A Retrieval-Augmented Generation (RAG) based chatbot for nutrition information using LLM and vector embeddings.

---

## Features

- Load nutrition data from USDA JSON files, PDFs, and CSV files
- Convert USDA nutrition data to compact CSV format
- Create vector embeddings using Sentence Transformers
- Store embeddings in FAISS vector database
- Retrieve nutrition information based on queries

---

## Tech Stack

- Python 3.11+
- LangChain Community
- Sentence Transformers
- FAISS (Facebook AI Similarity Search)
- HuggingFace Embeddings
- Pandas

---

## Project Structure

nutrition_chatbot_rag/
├── data/
│   ├── csv/                    # Processed nutrition data in CSV format
│   ├── json/                   # USDA nutrition data in JSON format
│   └── pdf/                    # Nutrition documents and resources
├── create_memory_llm.py        # Create vector embeddings and FAISS database
├── usda_to_compact.py          # Convert USDA JSON to compact CSV format
├── .env                        # Environment variables
├── .gitignore
└── README.md

---

## Setup

### 1. Clone the repository:
```bash
git clone https://github.com/manaswi-siripurapu/nutrition_chatbot_rag.git
cd nutrition_chatbot_rag
```
````markdown
# Nutrition Vector Embedding Pipeline

## Setup

### 1. Create a Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
````

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the root directory and add:

```env
HF_TOKEN=your_huggingface_token
```

---

## Usage

### Step 1: Convert USDA JSON to CSV

#### Description

Converts USDA nutrition dataset from JSON format into a compact CSV format for downstream processing.

#### Instructions

1. Place your USDA JSON file inside:

   ```
   data/json/
   ```
2. Run the script:

   ```bash
   python usda_to_compact.py
   ```

#### Output

* Compact CSV file stored in:

  ```
  data/csv/
  ```

---

### Step 2: Create Vector Embeddings

#### Description

Generates vector embeddings from nutrition data and documents, and stores them for similarity search.

#### Run

```bash
python create_memory_llm.py
```

#### What This Script Does

* Loads PDF documents from `data/pdf/`
* Loads structured CSV data from `data/csv/`
* Splits documents into semantic chunks
* Generates embeddings using Sentence Transformers
* Stores embeddings in a FAISS index for fast retrieval

---

## Data Formats

### Input Data

#### JSON

* Source: USDA nutrition database
* Format: Raw structured nutrition data

#### CSV

* Cleaned and structured nutrition dataset

#### PDF

* External nutrition-related documents and references

---

### Output Data

#### CSV

* Processed nutrition data
* Includes nutrients, portions, and structured fields

#### FAISS Index

* High-dimensional vector embeddings
* Enables similarity search and retrieval-based applications

---

## Author

**Manaswi Siripurapu**
GitHub: [https://github.com/manaswi-siripurapu](https://github.com/manaswi-siripurapu)

```
```
