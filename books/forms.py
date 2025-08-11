from django import forms
from .models import Book
import datetime

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'published_date']

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

    def clean_title(self):
        title = self.cleaned_data.get('title')
        if '禁止' in title:
            raise forms.ValidationError("タイトルに『禁止』という文字は使えません。")
        return title

    def clean_published_date(self):
        pub_date = self.cleaned_data.get('published_date')
        if pub_date > datetime.date.today():
            raise forms.ValidationError("出版日は未来に設定できません。")
        return pub_date
