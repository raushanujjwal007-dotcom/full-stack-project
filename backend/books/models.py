from django.db import models


class Book(models.Model):
    """
    Stores metadata for each book scraped from the web.
    Think of this as one row = one book.
    """
    title = models.CharField(max_length=500)
    author = models.CharField(max_length=300, blank=True)
    rating = models.FloatField(null=True, blank=True)      
    reviews_count = models.IntegerField(null=True, blank=True)
    description = models.TextField(blank=True)
    book_url = models.URLField(max_length=1000, blank=True)
    cover_image_url = models.URLField(max_length=1000, blank=True)
    genre = models.CharField(max_length=200, blank=True)   
    summary = models.TextField(blank=True)                 
    sentiment = models.CharField(max_length=100, blank=True) 
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at'] 


class BookChunk(models.Model):
    """
    Stores text chunks of each book for RAG (Retrieval Augmented Generation).
    We split book descriptions into smaller pieces so the AI can search them.
    """
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='chunks')
    chunk_text = models.TextField()
    chunk_index = models.IntegerField()   

    def __str__(self):
        return f"{self.book.title} - Chunk {self.chunk_index}"


class QAHistory(models.Model):
    """
    Saves user questions and AI answers (chat history).
    """
    question = models.TextField()
    answer = models.TextField()
    source_books = models.ManyToManyField(Book, blank=True)  
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question[:50]

    class Meta:
        ordering = ['-created_at']