import os
from dotenv import load_dotenv
from src.vectorstore import FaissVectorStore
from langchain_ollama import ChatOllama

load_dotenv()

class RAGSearch:
    def __init__(
        self,
        persist_dir: str = "faiss_store",
        embedding_model: str = "all-MiniLM-L6-v2",
        llm_model: str = "llama3.2:latest",
        base_url: str | None = None,
        num_ctx: int = 4096,
        num_predict: int = 512,
    ):
        self.vectorstore = FaissVectorStore(persist_dir, embedding_model)
        # Load or build vectorstore
        faiss_path = os.path.join(persist_dir, "faiss.index")
        meta_path = os.path.join(persist_dir, "metadata.pkl")
        if not (os.path.exists(faiss_path) and os.path.exists(meta_path)):
            from data_loader import load_all_documents
            docs = load_all_documents("data")
            self.vectorstore.build_from_documents(docs)
        else:
            self.vectorstore.load()

        resolved_base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
        self.llm = ChatOllama(
            model=llm_model,
            base_url=resolved_base_url,
            temperature=0,
            num_ctx=num_ctx,
            num_predict=num_predict,
        )
        print(f"[INFO] Ollama LLM initialized: {llm_model} ({resolved_base_url})")

    def search_and_summarize(self, query: str, top_k: int = 5) -> str:
        results = self.vectorstore.query(query, top_k=top_k)
        texts = [r["metadata"].get("text", "") for r in results if r["metadata"]]
        context = "\n\n".join(texts)
        if not context:
            return "No relevant documents found."
        prompt = (
            f"Summarize the following context concisely to answer the query: '{query}'\n\n"
            f"Context:\n{context}\n\n"
            "Summary:"
        )
        response = self.llm.invoke(prompt)
        return response.content

# Example usage
if __name__ == "__main__":
    rag_search = RAGSearch()
    query = "What is attention mechanism?"
    summary = rag_search.search_and_summarize(query, top_k=5)
    print("Summary:", summary)