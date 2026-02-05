# Brain Package

The **Brain** package manages episodic memory and context for the AI Gateway, storing interaction history in a vector database for semantic retrieval.

## Component Diagram

![Brain Package Components](../../docs/assets/brain-arch.png)

## Usage

This package acts as a library.

### Initialization

```python
from brain.memory import EpisodicMemory

# Initialize with persistence
mem = EpisodicMemory(persist_directory="./chroma")
```

### Core Methods

- `store(session_id, user_message, ai_response)`: Saves a turn of conversation.
- `retrieve(session_id, query, limit=5)`: Fetches relevant past interactions.

## Dependencies

- **ChromaDB**: The vector store backend.
- **Pydantic**: For strict typing of memory objects.
