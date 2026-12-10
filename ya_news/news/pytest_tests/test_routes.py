from http import HTTPStatus

import pytest


@pytest.mark.parametrize(
    ('name', 'client_fixture', 'expected_status'),
    [
        ('home', 'client', HTTPStatus.OK),
        ('detail', 'client', HTTPStatus.OK),
        ('login', 'client', HTTPStatus.OK),
        ('signup', 'client', HTTPStatus.OK),
        ('edit', 'author_client', HTTPStatus.OK),
        ('delete', 'author_client', HTTPStatus.OK),
        ('edit', 'reader_client', HTTPStatus.NOT_FOUND),
        ('delete', 'reader_client', HTTPStatus.NOT_FOUND),
    ],
)
def test_page_status_codes(
    request,
    urls,
    name,
    client_fixture,
    expected_status,
):
    client = request.getfixturevalue(client_fixture)
    url = urls[name]

    response = client.get(url)

    assert response.status_code == expected_status


@pytest.mark.parametrize(
    'name',
    ('edit', 'delete')
)
def test_anonymous_redirect_to_login(
    request,
    urls,
    name
):
    client = request.getfixturevalue('client')
    url = urls[name]

    response = client.get(url)

    expected_url = f"{urls['login']}?next={url}"

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url
