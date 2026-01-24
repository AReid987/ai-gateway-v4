import chromadb
import os
import uuid
from typing import List, Dict, Optional
from pydantic import BaseModel

class MemoryItem(BaseModel):
    content: str
    metadata: Dict[str, str] = {}
    id: Optional[str] = None

class EpisodicMemory:
    def __init__(self):
        # Determine host based on environment (Docker or Local)
        self.chroma_host = os.getenv("CHROMA_HOST", "localhost")
        self.chroma_port = int(os.getenv("CHROMA_PORT", 8000))

        self.client = chromadb.HttpClient(host=self.chroma_host, port=self.chroma_port)
        self.collection = self.client.get_or_create_collection(name="episodic_memory")

    def add_memory(self, content: str, metadata: Dict[str, str] = {}):
        """Adds a new memory to the episodic store."""
        mem_id = str(uuid.uuid4())
        self.collection.add(
            documents=[content],
            metadatas=[metadata],
            ids=[mem_id]
        )
        print(f"[Brain] Added memory: {mem_id}")
        return mem_id

    def recall(self, query: str, n_results: int = 5) -> List[Dict]:
        """Retrieves relevant memories based on query similarity."""
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )

        memories = []
        if results["documents"]:
            for i, doc in enumerate(results["documents"][0]):
                memories.append({
                    "content": doc,
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if results["distances"] else None
                })

        print(f"[Brain] Recalled {len(memories)} memories for query: '{query}'")
        return memories

    def get_golden_rules(self) -> List[str]:
        """
        Retrieves high-priority 'Golden Rules' or 'Learnings'
        that should always be in context.
        """
        results = self.collection.query(
            query_texts=["golden rule important lesson"],
            n_results=10,
            where={"tag": "golden_rule"}
        )
        if results["documents"]:
            return results["documents"][0]
        return []
