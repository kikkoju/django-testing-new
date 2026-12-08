from http import HTTPStatus

import pytest
from django.urls import reverse


@pytest.mark.parametrize(
    'name',
    ('home', 'detail', 'login', 'signup')
)
def test_public_pages_are_available(client, urls, name):
    url = urls[name]

    response = client.get(url)

    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize(
    'name',
    ('edit', 'delete')
)
def test_private_pages_are_available_to_author(author_client, urls, name):
    url = urls[name]

    response = author_client.get(url)

    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize(
    'name',
    ('edit', 'delete')
)
def test_comment_pages_are_unavailable_to_reader(
    news,
    reader_client,
    urls,
    name
):
    url = urls[name]

    response = reader_client.get(url)

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.parametrize(
    'name',
    ('edit', 'delete')
)
def test_anonymous_user_is_redirected_to_login(
    news,
    client,
    urls,
    name,
):
    url = urls[name]
    login_url = urls['login']
    expected_url = f'{login_url}?next={url}'

    response = client.get(url)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url


def test_logout_accepts_post_request(author_client, db):
    url = reverse('users:logout')

    response = author_client.post(url)

    assert response.status_code == HTTPStatus.OK
    assert '_auth_user_id' not in author_client.session


def test_logout_rejects_get_request(client):
    url = reverse('users:logout')

    response = client.get(url)

    assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED
