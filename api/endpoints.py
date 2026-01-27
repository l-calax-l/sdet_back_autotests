class APIEndpoints:
    """Endpoints для WordPress REST API v2"""

    POSTS = "/posts"

    @staticmethod
    def post_by_id(post_id: int) -> str:
        """Endpoint для конкретного поста: /posts/{id}"""
        return f"/posts/{post_id}"

    USERS = "/users"

    @staticmethod
    def user_by_id(user_id: int) -> str:
        """Endpoint для конкретного пользователя: /users/{id}"""
        return f"/users/{user_id}"
