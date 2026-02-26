from unittest.mock import MagicMock, patch

import pytest

from app.services.github_service import GitHubService


@pytest.fixture
def mock_github():
    with patch("app.services.github_service.Github") as MockGithub:
        mock_comment = MagicMock()
        mock_comment.url = "https://api.github.com/gists/abc123/comments/1"

        mock_gist = MagicMock()
        mock_gist.create_comment.return_value = mock_comment

        mock_instance = MagicMock()
        mock_instance.get_gist.return_value = mock_gist

        MockGithub.return_value = mock_instance

        yield MockGithub, mock_instance, mock_gist, mock_comment


class TestGitHubService:
    def test_post_gist_comment_calls_create_comment_with_correct_text(self, mock_github):
        _, mock_instance, mock_gist, _ = mock_github
        service = GitHubService(token="fake-token")

        service.post_gist_comment("gist-id-123", "34°C e nublado em São Paulo em 12/12.")

        mock_gist.create_comment.assert_called_once_with("34°C e nublado em São Paulo em 12/12.")

    def test_post_gist_comment_returns_url(self, mock_github):
        _, _, _, mock_comment = mock_github
        service = GitHubService(token="fake-token")

        result = service.post_gist_comment("gist-id-123", "some comment")

        assert result == mock_comment.url

    def test_post_gist_comment_fetches_correct_gist(self, mock_github):
        _, mock_instance, _, _ = mock_github
        service = GitHubService(token="fake-token")

        service.post_gist_comment("my-gist-id", "comment")

        mock_instance.get_gist.assert_called_once_with("my-gist-id")
