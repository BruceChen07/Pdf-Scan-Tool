# PDF OCR and Structure Analysis Project

This project uses `mineru` to perform Optical Character Recognition (OCR) and layout analysis on PDF files. It extracts text, tables, and other structured information from documents.

The main script `src/main.py` is designed to process all PDF files within a specified input directory and save the structured output to an output directory.

## Features

-   Processes multiple PDF files in a batch.
-   Uses `mineru` for high-quality text and table extraction.
-   Robust command execution that tries multiple strategies to process a file.
-   Structured output for easy integration with other systems (e.g., RAG pipelines).

## Project Structure

```
.
├── data/
│   └── .gitkeep        # Place your input PDF files here
├── output/
│   └── .gitkeep        # Extracted data will be saved here
├── src/
│   └── main.py         # Main processing script
├── .gitignore          # Files and directories to be ignored by Git
└── requirements.txt    # Python dependencies
```

## Setup and Installation

Follow these steps to set up the project environment on a new machine.

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd <your-repository-name>
```

### 2. Create a Virtual Environment

It is highly recommended to use a virtual environment to manage dependencies.

```bash
# For Windows
python -m venv venv
venv\Scripts\activate

# For macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

Install all required Python packages using the `requirements.txt` file.

```bash
pip install -r requirements.txt
```

**Note on PyTorch:** The `requirements.txt` file includes `torch`. For some systems, especially if you want to leverage a GPU, you might need a specific version. Please visit the [official PyTorch website](https://pytorch.org/get-started/locally/) to find the correct installation command for your system. For a standard CPU-only setup, the command in `requirements.txt` should suffice.

## How to Use

1.  **Place PDF Files**: Put the PDF files you want to process into the `data/` directory.

2.  **Run the Script**: Execute the `main.py` script from the project root directory.

    ```bash
    python src/main.py --input data --output output
    ```

3.  **Check the Output**: The script will process each PDF and save the extracted, structured data in the `output/` directory. Each PDF will have its own subdirectory containing the results.

## For RAG Integration

The structured output from this project (usually in JSON or Markdown format) is ideal for building a knowledge base for a Retrieval-Augmented Generation (RAG) system.

1.  **Process PDFs**: Run this project to convert your document library into structured data.
2.  **Chunk & Embed**: Parse the output files, create meaningful "chunks" of information (e.g., paragraphs, table rows), and convert them into vector embeddings.
3.  **Load into Vector DB**: Store the chunks and their embeddings in a vector database (e.g., Pinecone, Chroma, FAISS).
4.  **Query**: Your RAG application can then query this database to find relevant context for answering user questions.