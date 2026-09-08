
from backend.retriever import retrieve_documents
from backend.generator import generate_answer


def run_rag_pipeline(
    question: str,
    top_k: int = 5,
    filename: str | None = None
) -> dict:

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    retrieved_chunks = retrieve_documents(
        query=question,
        top_k=top_k,
        filename=filename
    )

    result = generate_answer(
        query=question,
        retrieved_chunks=retrieved_chunks
    )

    return {
        "question": question,
        "answer": result["answer"],
        "sources": result["sources"],
        "retrieved_chunks": len(retrieved_chunks)
    }
