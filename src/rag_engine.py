import os
import glob
from typing import List, Dict
import openai

# For a real implementation, we would use LangChain's VectorStore.
# For this prototype without heavy dependencies setup, we will use a simple
# keyword/context loading mechanism + OpenAI ChatCompletion.

class SimpleRAGEngine:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self.documents = self._load_documents()

    def _load_documents(self) -> Dict[str, str]:
        """Loads all markdown files from the data directory."""
        docs = {}
        files = glob.glob(os.path.join(self.data_dir, "*.md"))
        for f in files:
            with open(f, 'r', encoding='utf-8') as file:
                docs[os.path.basename(f)] = file.read()
        return docs

    def retrieve_context(self, query: str) -> str:
        """
        Naive retrieval: returns snippets from documents that contain keywords from the query.
        In a production system, this would use embeddings (e.g., ChromaDB).
        """
        # Split query into keywords (ignoring small words)
        keywords = [w.lower() for w in query.split() if len(w) > 3]
        
        relevant_sections = []
        
        for doc_name, content in self.documents.items():
            lines = content.split('\n')
            for i, line in enumerate(lines):
                # Simple sliding window or paragraph check
                if any(k in line.lower() for k in keywords):
                    # Grab surrounding context
                    start = max(0, i - 2)
                    end = min(len(lines), i + 5)
                    snippet = "\n".join(lines[start:end])
                    relevant_sections.append(f"Source: {doc_name}\n...\n{snippet}\n...")
        
        # Limit context size
        return "\n\n".join(relevant_sections[:5])

    def generate_response(self, query: str, api_key: str) -> str:
        """
        Generates a response from the LLM based on the query and retrieved context.
        """
        client = openai.OpenAI(api_key=api_key)
        
        context = self.retrieve_context(query)
        
        system_prompt = """You are a PRA Regulatory Reporting Assistant. 
        Your goal is to help populate a COREP Own Funds (C 01.00) report.
        Use the provided context from the PRA Rulebook and COREP Instructions.
        
        Output valid JSON that matches the following structure for the 'OwnFundsTemplate':
        {
            "r010": {"row_id": "010", "description": "...", "amount": 0.0, "regulation_ref": "..."},
            "r020": ...,
            "r030": ...,
            "r040": ...,
            "r050": ...,
            "r524": ...,
            "r529": ...
        }
        
        If the user provides specific numbers, use them. If not, use 0.0.
        Always cite the regulation reference (Article X) in the 'regulation_ref' field based on the context.
        """
        
        user_prompt = f"""
        Context:
        {context}
        
        User Query:
        {query}
        """
        
        response = client.chat.completions.create(
            model="gpt-4o",  # or gpt-3.5-turbo
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        return response.choices[0].message.content
