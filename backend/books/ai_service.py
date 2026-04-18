

import os
import json
import chromadb
from sentence_transformers import SentenceTransformer
import anthropic
from django.conf import settings




embedding_model = SentenceTransformer('all-MiniLM-L6-v2')


chroma_client = chromadb.PersistentClient(path=str(settings.CHROMA_PATH))
collection = chroma_client.get_or_create_collection(name="books")


claude_client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)




def chunk_text(text, chunk_size=300, overlap=50):
    """
    Splits a long text into overlapping chunks.
    Overlapping means each chunk shares some words with the previous one.
    This helps the AI find context that spans chunk boundaries.

    Example: chunk_size=300 words, overlap=50 means each chunk shares
    50 words with the previous chunk.
    """
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = ' '.join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap  

    return chunks




def store_embeddings(book_id, chunks):
    """
    Converts text chunks into vectors and stores them in ChromaDB.
    This is what makes RAG search possible.

    book_id: the database ID of the book
    chunks: list of text strings
    """
    for i, chunk in enumerate(chunks):
       
        embedding = embedding_model.encode(chunk).tolist()

       
        collection.add(
            documents=[chunk],
            embeddings=[embedding],
            metadatas=[{"book_id": str(book_id), "chunk_index": i}],
            ids=[f"book_{book_id}_chunk_{i}"]
        )


def search_similar_chunks(question, n_results=5):
    """
    Given a user question, finds the most relevant book chunks.
    This is the 'Retrieval' part of RAG.

    Returns: list of relevant text chunks and their book IDs
    """

    question_embedding = embedding_model.encode(question).tolist()

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=n_results
    )

    chunks = results['documents'][0]         
    metadatas = results['metadatas'][0]       

    return chunks, metadatas



def generate_ai_insights(book):
    """
    Generates 3 AI insights for a book: summary, genre, sentiment.
    Uses Claude API.

    book: a Book model instance
    Returns: dict with summary, genre, sentiment
    """
    prompt = f"""
    You are a literary analysis assistant. Given the following book information,
    provide insights in valid JSON format only. No extra text.

    Book Title: {book.title}
    Author: {book.author}
    Description: {book.description[:1000]}

    Return ONLY this JSON:
    {{
        "summary": "A 2-3 sentence summary of the book",
        "genre": "The most likely genre (e.g. Fiction, Mystery, Romance, etc.)",
        "sentiment": "positive, negative, or neutral (based on tone of description)"
    }}
    """

    try:
        message = claude_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )

        response_text = message.content[0].text.strip()

      
        response_text = response_text.replace('```json', '').replace('```', '').strip()
        insights = json.loads(response_text)
        return insights

    except Exception as e:
        print(f"AI insight error: {e}")
        return {
            "summary": "",
            "genre": "Unknown",
            "sentiment": "neutral"
        }


def answer_question(question):
    """
    Full RAG pipeline:
    1. Search for relevant chunks
    2. Build context from chunks
    3. Ask Claude to answer using that context
    4. Return answer with source citations

    Returns: dict with answer and source book IDs
    """

    chunks, metadatas = search_similar_chunks(question, n_results=5)

    if not chunks:
        return {"answer": "I couldn't find relevant information.", "source_book_ids": []}


    context = "\n\n".join([f"[Source {i+1}]: {chunk}" for i, chunk in enumerate(chunks)])

    
    source_book_ids = list(set([int(m['book_id']) for m in metadatas]))

    prompt = f"""
    You are a knowledgeable book assistant. Use the context below to answer the question.
    Always cite which source (e.g., [Source 1]) you used. If the context doesn't have
    enough info, say so honestly.

    Context:
    {context}

    Question: {question}

    Answer:
    """

    try:
        message = claude_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=800,
            messages=[{"role": "user", "content": prompt}]
        )
        answer = message.content[0].text.strip()

    except Exception as e:
        answer = f"Error generating answer: {str(e)}"

    return {
        "answer": answer,
        "source_book_ids": source_book_ids
    }



def get_recommendations(book):
    """
    Finds books similar to the given book using vector similarity.
    'If you liked X, you might like Y'

    Returns: list of similar book IDs
    """
    if not book.description:
        return []

    book_embedding = embedding_model.encode(book.description[:500]).tolist()

    try:
        results = collection.query(
            query_embeddings=[book_embedding],
            n_results=6,  
            where={"book_id": {"$ne": str(book.id)}} 
        )

    
        book_ids = []
        seen = set()
        for meta in results['metadatas'][0]:
            bid = int(meta['book_id'])
            if bid not in seen and bid != book.id:
                seen.add(bid)
                book_ids.append(bid)

        return book_ids[:5] 

    except Exception as e:
        print(f"Recommendation error: {e}")
        return []