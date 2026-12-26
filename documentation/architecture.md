# Architecture Diagrams

## Task 1: Intelligent Maintenance Agent
```mermaid
flowchart LR
    A[User / Complaint Input] --> B[models.py Validation]
    B --> C[classifier.py]
    C --> D[Priority Assignment]
    D --> E[(SQLite Deduplication)]
    E --> F[prompt.py / JSON Output]
