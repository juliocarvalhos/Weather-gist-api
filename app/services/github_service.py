from github import Auth, Github


class GitHubService:
    def __init__(self, token: str):
        self._github = Github(auth=Auth.Token(token))

    def post_gist_comment(self, gist_id: str, comment: str) -> str:
        gist = self._github.get_gist(gist_id)
        created = gist.create_comment(comment)
        return created.url
