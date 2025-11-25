from langchain_community.document_loaders import JSONLoader
from langchain.embeddings import CacheBackedEmbeddings
from langchain.storage import LocalFileStore
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
import os
import json
import torch

class QueryClassifier:
    def __init__(self):
        # Initialize embeddings first
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"Using {device} for query classification embeddings")
        
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/paraphrase-MiniLM-L6-v2",
            model_kwargs={'device': device},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # Initialize the RAG system for query classification
        if os.path.exists("query_index"):
            try:
                self.classifier = FAISS.load_local("query_index", self.embeddings, allow_dangerous_deserialization=True)
            except Exception as e:
                print(f"Failed to load existing index: {e}, creating new one...")
                self.classifier = self._create_classifier()
        else:
            self.classifier = self._create_classifier()

    def _create_classifier(self):
        # Load existing examples from general.json if it exists
        examples = []
        if os.path.exists("RAG/general.json"):
            with open("RAG/general.json", "r") as f:
                json_data = json.load(f)
                for item in json_data:
                    if "query" in item:
                        query_type = item.get("type", "general")  # Default to "general" if type is missing
                        examples.append(Document(
                            page_content=item["query"],
                            metadata={"type": query_type}
                        ))
        
        # Add additional examples for basic functionality
        basic_examples = [
            {"query": "what's the temperature", "type": "indoor_temperature"},
            {"query": "how hot is it", "type": "indoor_temperature"},
            {"query": "what's the weather like", "type": "weather"},
            {"query": "tell me the weather", "type": "weather"},
            {"query": "hello", "type": "greeting"},
            {"query": "hi", "type": "greeting"},
            {"query": "goodbye", "type": "farewell"},
        ]
        
        for ex in basic_examples:
            examples.append(Document(
                page_content=ex["query"],
                metadata={"type": ex["type"]}
            ))

        # Create embeddings and classifier using a small, efficient model
        store = LocalFileStore("./embeddings_cache")
        cached_embeddings = CacheBackedEmbeddings.from_bytes_store(
            underlying_embeddings=self.embeddings,
            document_embedding_cache=store,
            namespace=self.embeddings.model_name
        )
        classifier = FAISS.from_documents(documents=examples, embedding=cached_embeddings)
        classifier.save_local("query_index")
        return classifier

    def classify_query(self, query):
        """Classify the type of query"""
        try:
            retriever = self.classifier.as_retriever(search_kwargs={"k": 1})
            results = retriever.invoke(query)
            if results and len(results) > 0:
                return results[0].metadata.get("type", "unknown")
        except Exception as e:
            print(f"Error in query classification: {str(e)}")
        return "unknown"
