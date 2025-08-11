from django.views.generic import TemplateView
from django.shortcuts import get_object_or_404, redirect
from .models import Book
from .forms import BookForm
import datetime

class BookListView(TemplateView):
    template_name = 'books/list.html'

    def get(self, request, *args, **kwargs):
        books = Book.objects.all()
        return self.render_to_response({'book_list': books})

class BookDetailView(TemplateView):
    template_name = 'books/detail.html'

    def get(self, request, pk, *args, **kwargs):
        book = get_object_or_404(Book, pk=pk)
        return self.render_to_response({'book': book})

class BookCreateView(TemplateView):
    template_name = 'books/form.html'

    def get(self, request, *args, **kwargs):
        form = BookForm(initial={'title': '', 'author': '', 'published_date': datetime.date.today()})
        return self.render_to_response({'form_data': form})

    def post(self, request, *args, **kwargs):
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('book-list')
        return self.render_to_response({'form_data': form})
