import axios from 'axios';

const API = axios.create({
  baseURL: 'http://localhost:8000/api',
});

export const fetchBooks = () => API.get('/books/');
export const fetchBookDetail = (id) => API.get(`/books/${id}/`);
export const fetchRecommendations = (id) => API.get(`/books/${id}/recommendations/`);
export const scrapeBooks = (maxPages) => API.post('/scrape/', { max_pages: maxPages });
export const askQuestion = (question) => API.post('/ask/', { question });
export const fetchHistory = () => API.get('/history/');