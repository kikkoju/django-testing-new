from django.urls import reverse

from news.forms import CommentForm

NEWS_ON_PAGE_LIMIT = 10


def test_news_count_on_page_is_limited(
        news_list,
        author_client,
):
    response = author_client.get(reverse('news:home'))
    object_list = response.context['object_list']

    assert len(object_list) == NEWS_ON_PAGE_LIMIT


def test_news_are_sorted_newest_first(
        news_list,
        author_client,
):
    response = author_client.get(reverse('news:home'))
    object_list = list(response.context['object_list'])
    expected_news = list(reversed(news_list))[:NEWS_ON_PAGE_LIMIT]

    assert object_list == expected_news


def test_comments_are_sorted_newest_first(
        comments,
        author_client,
        urls,
):
    response = author_client.get(urls['detail'])
    comment_set = list(response.context['news'].comment_set.all())
    expected_comments = list(comments)

    assert comment_set == expected_comments


def test_anonymous_user_does_not_get_comment_form(client, urls):
    response = client.get(urls['detail'])

    assert 'form' not in response.context


def test_authorized_user_gets_comment_form(author_client, urls):
    response = author_client.get(urls['detail'])

    assert 'form' in response.context
    assert isinstance(response.context['form'], CommentForm)
