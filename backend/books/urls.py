from django.urls import path
from . import views

urlpatterns = [
    path('books/', views.BookListView.as_view(), name='book-list'),
    path('books/<int:pk>/', views.BookDetailView.as_view(), name='book-detail'),
    path('books/<int:pk>/recommendations/', views.BookRecommendationView.as_view(), name='book-recommendations'),
    path('scrape/', views.ScrapeAndProcessView.as_view(), name='scrape'),
    path('ask/', views.AskQuestionView.as_view(), name='ask-question'),
    path('history/', views.QAHistoryView.as_view(), name='qa-history'),
]