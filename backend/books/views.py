
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from .models import Book, BookChunk, QAHistory
from .serializers import BookSerializer, BookListSerializer, QAHistorySerializer
from .scraper import scrape_books
from .ai_service import (
    generate_ai_insights, store_embeddings, chunk_text,
    answer_question, get_recommendations
)


class BookListView(APIView):
    """
    GET /api/books/ — Returns a list of all books
    """
    def get(self, request):
        books = Book.objects.all()
        serializer = BookListSerializer(books, many=True)
        return Response(serializer.data)


class BookDetailView(APIView):
    """
    GET /api/books/<id>/ — Returns full details for one book
    """
    def get(self, request, pk):
        book = get_object_or_404(Book, pk=pk)
        serializer = BookSerializer(book)
        return Response(serializer.data)


class BookRecommendationView(APIView):
    """
    GET /api/books/<id>/recommendations/ — Returns similar books
    """
    def get(self, request, pk):
        book = get_object_or_404(Book, pk=pk)

        
        recommended_ids = get_recommendations(book)

      
        recommended_books = Book.objects.filter(id__in=recommended_ids)
        serializer = BookListSerializer(recommended_books, many=True)

        return Response({
            "book": book.title,
            "recommendations": serializer.data
        })


class ScrapeAndProcessView(APIView):
    """
    POST /api/scrape/ — Scrapes books from web, generates AI insights, stores everything
    Body: { "max_pages": 2 }
    """
    def post(self, request):
        max_pages = request.data.get('max_pages', 2)  

       
        print("Starting scrape...")
        scraped_books = scrape_books(max_pages=max_pages)

        if not scraped_books:
            return Response({"error": "No books found"}, status=400)

        saved_count = 0

        for book_data in scraped_books:
            
            if Book.objects.filter(title=book_data['title']).exists():
                continue

            
            book = Book.objects.create(**book_data)

           
            if book.description:
                insights = generate_ai_insights(book)
                book.summary = insights.get('summary', '')
                book.genre = insights.get('genre', '')
                book.sentiment = insights.get('sentiment', '')
                book.save()

             
                chunks = chunk_text(book.description)

                # Step 5: Save chunks to MySQL
                for i, chunk_text_val in enumerate(chunks):
                    BookChunk.objects.create(
                        book=book,
                        chunk_text=chunk_text_val,
                        chunk_index=i
                    )

                
                store_embeddings(book.id, chunks)

            saved_count += 1

        return Response({
            "message": f"Successfully processed {saved_count} books",
            "total_scraped": len(scraped_books)
        })


class AskQuestionView(APIView):
    """
    POST /api/ask/ — Answers a question using RAG
    Body: { "question": "What are some mystery books?" }
    """
    def post(self, request):
        question = request.data.get('question', '').strip()

        if not question:
            return Response({"error": "Question is required"}, status=400)

        cached = QAHistory.objects.filter(question=question).first()
        if cached:
            serializer = QAHistorySerializer(cached)
            return Response({**serializer.data, "cached": True})

       
        result = answer_question(question)

       
        qa = QAHistory.objects.create(
            question=question,
            answer=result['answer']
        )

        # Link source books
        source_books = Book.objects.filter(id__in=result['source_book_ids'])
        qa.source_books.set(source_books)

        serializer = QAHistorySerializer(qa)
        return Response({**serializer.data, "cached": False})


class QAHistoryView(APIView):
    """
    GET /api/history/ — Returns past Q&A history
    """
    def get(self, request):
        history = QAHistory.objects.all()[:20]
        serializer = QAHistorySerializer(history, many=True)
        return Response(serializer.data)