# app/application/use_cases/auth/logout.py
from app.domain.exceptions import SimpleError
from app.domain.repositories.token_blacklist_repository import TokenBlacklistRepository
from app.domain.services.token_service import TokenService


class LogoutUseCase:
    def __init__(self, blacklist: TokenBlacklistRepository, tokens: TokenService) -> None:
        self.blacklist = blacklist
        self.tokens = tokens

    def execute(self, refresh_token: str | None, user_id: int | None = None) -> str:
        if not refresh_token:
            raise SimpleError("Refresh token is required.")

        try:
            claims = self.tokens.decode(refresh_token)
        except Exception as exc:
            raise SimpleError("Token is invalid or expired.") from exc

        jti = claims.get("jti")
        if claims.get("type") != "refresh" or not jti:
            raise SimpleError("Token is invalid or expired.")

        if user_id is not None and str(claims.get("sub")) != str(user_id):
            raise SimpleError("Token is invalid or expired.")

        if self.blacklist.exists(jti):
            raise SimpleError("Token is invalid or expired.")

        self.blacklist.add(jti)
        return "Session closed successfully."