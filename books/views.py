from django.views.generic import TemplateView, FormView
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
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

class BookCreateView(FormView):
    template_name = 'books/form.html'
    form_class = BookForm
    success_url = reverse_lazy('book-list')

    """
        各メソッドの呼び出し順と利用方法
        GETリクエスト時の流れ：
        1.get_form_class() - 使用するFormクラスを取得
        2.get_initial() - フォームの初期値を設定
        3.get_form_kwargs() - フォーム生成時の引数を準備
        4.get_form() - 実際のFormインスタンスを生成
        5.get_context_data() - テンプレートコンテキストを準備
        6.テンプレートレンダリング
        
        POSTリクエスト時の流れ：
        1.get_form_class()
        2.get_form_kwargs() - POST/FILESデータも含む
        3.get_form()
        4.form.is_valid()の判定
            4-1.成功時: form_valid() → get_success_url() → リダイレクト
            4-2.失敗時: form_invalid() → get_context_data() → テンプレート再表示
    """

    def get_initial(self):
        """
        フォーム初期値を設定
        最後に登録されたBookレコードを初期値として設定
        """
        initial = super().get_initial()

        try:
            # 最後に作成されたBookレコードを取得
            last_book = Book.objects.latest('id')
            initial['title'] = last_book.title
            initial['author'] = last_book.author
            initial['published_date'] = last_book.published_date
        except Book.DoesNotExist:
            initial['title'] = 'タイトル初期値'
            initial['author'] = '作者初期値'
            initial['published_date'] = datetime.date.today()

        return initial

    def get_form_kwargs(self):
        """
        フォーム生成時の追加引数を設定
        """
        kwargs = super().get_form_kwargs()
        kwargs['initial'] = self.get_initial()
        # requestもフォームに渡す例
        kwargs['request'] = self.request
        return kwargs

    def get_form(self, form_class=None):
        """
        実際にフォームインスタンスを生成
        """
        if form_class is None:
            form_class = self.get_form_class()
        return form_class(**self.get_form_kwargs())

    def form_valid(self, form):
        """
        バリデーション成功時
        """
        form.save()
        return super().form_valid(form)

    def form_invalid(self, form):
        """
        バリデーション失敗時
        """
        return self.render_to_response(self.get_context_data(form=form))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_data'] = context['form']
        return context
