from http import HTTPStatus

import pytest


@pytest.mark.parametrize(
    ('name', 'client_fixture', 'expected_status', 'redirect_to_login'),
    [
        ('home', 'client', HTTPStatus.OK, False),
        ('detail', 'client', HTTPStatus.OK, False),
        ('login', 'client', HTTPStatus.OK, False),
        ('signup', 'client', HTTPStatus.OK, False),
        ('edit', 'author_client', HTTPStatus.OK, False),
        ('delete', 'author_client', HTTPStatus.OK, False),
        ('edit', 'reader_client', HTTPStatus.NOT_FOUND, False),
        ('delete', 'reader_client', HTTPStatus.NOT_FOUND, False),
        ('edit', 'client', HTTPStatus.FOUND, True),
        ('delete', 'client', HTTPStatus.FOUND, True),
    ],
)
def test_page_status_codes(
    request,
    urls,
    name,
    client_fixture,
    expected_status,
    redirect_to_login,
):
    client = request.getfixturevalue(client_fixture)
    url = urls[name]

    response = client.get(url)

    assert response.status_code == expected_status

    if redirect_to_login:
        expected_url = f"{urls['login']}?next={url}"
        assert response.url == expected_url
