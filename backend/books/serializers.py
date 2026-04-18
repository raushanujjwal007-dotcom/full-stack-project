from rest_framework import serializers
from .models import Book, QAHistory


class BookSerializer(serializers.ModelSerializer):
    """Serializes all book fields"""
    class Meta:
        model = Book
        fields = '__all__'  


class BookListSerializer(serializers.ModelSerializer):
    """A lighter serializer for listing books (less data = faster)"""
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'rating', 'reviews_count',
                  'description', 'book_url', 'cover_image_url', 'genre', 'sentiment']


class QAHistorySerializer(serializers.ModelSerializer):
    """Serializes Q&A history"""
    source_books = BookListSerializer(many=True, read_only=True)

    class Meta:
        model = QAHistory
        fields = '__all__'