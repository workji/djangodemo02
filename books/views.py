from django.views.generic import TemplateView
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from .models import Book
import datetime

class BookListView(TemplateView):
    template_name = 'books/list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Book全件取得
        context['book_list'] = Book.objects.all()
        return context


class BookDetailView(TemplateView):
    template_name = 'books/detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        book_id = kwargs.get('pk')
        # 該当Book取得（404ならNotFound）
        context['object'] = get_object_or_404(Book, pk=book_id)
        return context


class BookCreateView(TemplateView):
    template_name = 'books/form.html'

    def post(self, request, *args, **kwargs):
        # 入力値の取得 & 前後の空白除去
        title = (request.POST.get('title') or '').strip()
        author = (request.POST.get('author') or '').strip()
        published_date_str = (request.POST.get('published_date') or '').strip()

        errors = []
        cleaned_data = {
            'title': title,
            'author': author,
            'published_date': None
        }

        # === 入力チェック ===
        if not title:
            errors.append("Title is required.")
        elif len(title) > 200:
            errors.append("Title must be 200 characters or fewer.")

        if not author:
            errors.append("Author is required.")
        elif len(author) > 100:
            errors.append("Author must be 100 characters or fewer.")

        if published_date_str:
            try:
                # 入力を YYYY-MM-DD に統一
                cleaned_data['published_date'] = datetime.datetime.strptime(
                    published_date_str, "%Y-%m-%d"
                ).date()
            except ValueError:
                errors.append("Published Date must be in YYYY-MM-DD format.")

        # === エラーがあれば再表示 ===
        if errors:
            context = self.get_context_data(**kwargs)
            context['errors'] = errors
            # 再表示用に入力値も渡す
            context['form_data'] = cleaned_data
            context['form_data']['published_date'] = published_date_str
            return self.render_to_response(context)

        # === 保存処理 ===
        Book.objects.create(
            title=cleaned_data['title'],
            author=cleaned_data['author'],
            published_date=cleaned_data['published_date']
        )

        # 作成後は一覧へリダイレクト
        return redirect(reverse('book-list'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # 初期表示用のフォームデータ
        context.setdefault('form_data', {
            'title': '',
            'author': '',
            'published_date': ''
        })
        return context
