
from backend.retriever import retrieve_documents
from backend.generator import generate_answer


def run_rag_pipeline(
    question: str,
    top_k: int = 5
) -> dict:
    """
    Execute the complete Retrieval-Augmented Generation pipeline.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    # 1. Retrieve relevant document chunks.
    retrieved_chunks = retrieve_documents(
        query=question,
        top_k=top_k
    )

    # 2. Generate a grounded answer.
    result = generate_answer(
        query=question,
        retrieved_chunks=retrieved_chunks
    )

    # 3. Return the complete response.
    return {
        "question": question,
        "answer": result["answer"],
        "sources": result["sources"],
        "retrieved_chunks": len(retrieved_chunks)
    }
