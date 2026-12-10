from http import HTTPStatus

import pytest
from pytest_django.asserts import assertFormError

from news.forms import BAD_WORDS, WARNING
from news.models import Comment


def test_anonymous_cannot_create_comment(
        client,
        urls,
        db,
):
    comments_before = Comment.objects.count()

    response = client.post(
        urls['detail'],
        data={'text': 'Текст комментария'},
    )

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == f"{urls['login']}?next={urls['detail']}"
    assert Comment.objects.count() == comments_before


def test_author_can_create_own_comment(
        author,
        author_client,
        comment,
        news,
        urls,
):
    form_data = {'text': comment.text}
    existing_ids = set(Comment.objects.values_list('pk', flat=True))

    response = author_client.post(
        urls['detail'],
        data=form_data,
    )

    new_comments = Comment.objects.exclude(pk__in=existing_ids)
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == f"{urls['detail']}#comments"
    assert new_comments.count() == 1

    created_comment = new_comments.get()
    assert created_comment.news == news
    assert created_comment.author == author
    assert created_comment.text == form_data['text']


@pytest.mark.parametrize('bad_word', BAD_WORDS)
def test_comment_with_bad_word_is_not_saved(
        bad_word,
        author_client,
        db,
        urls
):
    comments_before = Comment.objects.count()

    response = author_client.post(
        urls['detail'],
        data={'text': f'Комментарий со словом {bad_word}'},
    )

    assert response.status_code == HTTPStatus.OK
    assertFormError(response.context['form'], 'text', WARNING)
    assert Comment.objects.count() == comments_before


def test_author_can_edit_own_comment(
        comment,
        author_client,
        urls,
):
    url = urls['edit']
    comment_count = Comment.objects.count()
    form_data = {'text': 'Изменённый текст'}

    response = author_client.post(
        url,
        data=form_data
    )

    updated_comment = Comment.objects.get(pk=comment.pk)
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == f"{urls['detail']}#comments"
    assert Comment.objects.count() == comment_count
    assert updated_comment.news == comment.news
    assert updated_comment.author == comment.author
    assert updated_comment.text == form_data['text']


def test_author_can_delete_own_comment(
        comment,
        author_client,
        urls,
):
    url = urls['delete']

    response = author_client.post(url)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == f"{urls['detail']}#comments"
    assert not Comment.objects.filter(pk=comment.pk).exists()


@pytest.mark.parametrize(
    'action',
    ('edit', 'delete')
)
def test_reader_cannot_change_comment(
        action,
        comment,
        reader_client,
        urls,
):
    comment_count = Comment.objects.count()
    form_data = {'text': 'Чужой комментарий'}

    response = reader_client.post(
        urls[action],
        data=form_data,
    )

    update_comment = Comment.objects.get(pk=comment.pk)

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert Comment.objects.count() == comment_count
    assert update_comment.news == comment.news
    assert update_comment.author == comment.author
    assert update_comment.text == comment.text
