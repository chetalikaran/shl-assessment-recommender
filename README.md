# Assessment Recommendation System

An AI-powered assessment recommendation system that recommends the most relevant skill assessments based on job requirements.

The system analyzes job descriptions, extracts important skills and keywords, and recommends suitable assessments using semantic matching and information retrieval techniques.

---

## Problem Statement

Recruiters often spend significant time identifying the right assessments for different job roles. This project simplifies that process by automatically recommending the most relevant assessments based on the required skills and responsibilities mentioned in a job description.

---

## Features

- Recommend relevant assessments from a structured assessment catalog
- Match assessments using semantic search and keyword similarity
- REST API built using FastAPI
- Supports incomplete or conversational user queries
- Returns structured JSON responses
- Easy integration with recruitment platforms

---

## Tech Stack

- Python
- FastAPI
- JSON
- Information Retrieval
- Semantic Search
- REST APIs

---

## Project Workflow

Job Description
↓
Extract Skills & Keywords
↓
Search Assessment Catalog
↓
Rank Relevant Assessments
↓
Return Recommendations

---

## API Example

### Input

```json
{
  "query": "Looking for an assessment for a backend Python developer with FastAPI experience."
}
```

### Output

```json
{
  "recommendations": [
    {
      "assessment": "...",
      "type": "...",
      "url": "..."
    }
  ]
}
```

---

## Project Structure

```
assessment-recommendation-system/
│
├── app/
│   ├── main.py
│   ├── agent.py
│   ├── retriever.py
│   ├── catalog_loader.py
│   └── schemas.py
│
├── data/
│
├── README.md
│
├── requirements.txt
│
└── .gitignore
```

---

## Future Improvements

- Embedding-based semantic search
- Vector database integration
- Hybrid Retrieval (BM25 + Embeddings)
- LLM-powered reasoning
- Web interface
- Multi-language support

---

## Skills Demonstrated

- Python
- FastAPI
- REST API Development
- Information Retrieval
- Semantic Matching
- Backend Development
- JSON Processing
- API Design

---

## Author

**Chetali Karan**

Artificial Intelligence & Data Science

GitHub: https://github.com/chetalikaran

LinkedIn: https://www.linkedin.com/in/chetalikaran/



## Dataset

This project uses a structured assessment catalog that was provided as part of a technical assignment.

The dataset contains assessment metadata used for matching job requirements with relevant assessments.

The recommendation system and retrieval pipeline were designed and implemented independently using this dataset.
