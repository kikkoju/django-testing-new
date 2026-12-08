from datetime import timedelta

import pytest

from django.test import Client
from django.urls import reverse
from django.utils import timezone

from news.models import News, Comment


@pytest.fixture
def author(django_user_model, db):
    return django_user_model.objects.create(username='Автор')


@pytest.fixture
def reader(django_user_model, db):
    return django_user_model.objects.create(username='Читатель')


@pytest.fixture
def author_client(author, db):
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def reader_client(reader, db):
    client = Client()
    client.force_login(reader)
    return client


@pytest.fixture
def news(db):
    return News.objects.create(
        title='Новость',
        text='Текст тестовой новости',
    )


@pytest.fixture
def comment(news, author, db):
    return Comment.objects.create(
        news=news,
        author=author,
        text='Текст комментария',
    )


@pytest.fixture
def news_list(db):
    first_date = timezone.localdate() - timedelta(days=10)

    return News.objects.bulk_create(
        [
            News(
                title=f'Новость {index}',
                text='Текст тестовой новости',
                date=first_date + timedelta(days=index),
            )
            for index in range(10 + 1)
        ]
    )


@pytest.fixture
def comments(author, news, db):
    base_time = timezone.now()

    for index in range(3):
        comment = Comment.objects.create(
            news=news,
            author=author,
            text=f'Комментарий {index}',
        )
        Comment.objects.filter(pk=comment.pk).update(
            created=base_time + timedelta(minutes=index)
        )

    return Comment.objects.filter(news=news).order_by('created')


@pytest.fixture
def urls(news, comment):
    return {
        'home': reverse('news:home'),
        'detail': reverse('news:detail', kwargs={'pk': news.pk}),
        'edit': reverse('news:edit', kwargs={'pk': comment.pk}),
        'delete': reverse('news:delete', kwargs={'pk': comment.pk}),
        'login': reverse('users:login'),
        'logout': reverse('users:logout'),
        'signup': reverse('users:signup'),
    }
