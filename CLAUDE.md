# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a document editing service backend project designed to implement optimistic concurrency control for multi-user document editing. The project is currently in the initial development phase.

## Architecture Overview

The system follows a three-layer architecture as outlined in the product design document:

1. **Client Layer**: API clients and web interfaces
2. **Service Layer**: DocumentService for CRUD operations and VersionManager for concurrency control
3. **Storage Layer**: In-memory document store with thread-safe access

Key components to implement:
- `DocumentService`: Handles document CRUD operations
- `DocumentStore`: Thread-safe in-memory storage using `Dict[str, Document]`
- `VersionManager`: Implements optimistic concurrency control

## Data Model

The core entity is the `Document` class with the following attributes:
- `id`: UUID string
- `content`: Document content string
- `version`: Integer starting from 1
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

## Concurrency Control Strategy

The system uses Optimistic Concurrency Control (OCC):
- Each document has a version number
- Updates require providing the base version
- Version mismatch results in `VersionConflictError`
- Clients must retry with the latest version on conflicts

## Development Commands

Since this is a new Python project, you'll need to set up the following:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install dependencies (once requirements.txt is created)
pip install -r requirements.txt

# Run the application (once main.py is implemented)
python main.py

# Run tests (once test framework is set up)
pytest
```

## API Endpoints

The service should implement these REST endpoints:
- `POST /documents` - Create a new document
- `GET /documents/{doc_id}` - Read a document
- `PUT /documents/{doc_id}` - Update a document with version control

## Error Handling

Implement these custom exceptions:
- `DocumentNotFoundError`
- `VersionConflictError`
- `InvalidVersionError`

## Key Implementation Notes

1. **Thread Safety**: Use appropriate locking mechanisms for the in-memory store
2. **Version Management**: Always increment version on successful updates
3. **Error Responses**: Return detailed error information including current and provided versions on conflicts
4. **API Framework**: Consider using FastAPI or Flask for the REST API implementation
5. **Testing**: Implement comprehensive tests for concurrent update scenarios