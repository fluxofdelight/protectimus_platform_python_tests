class SoftwareTokens:
    SMART = "SMART"
    MAIL = "MAIL"

    __all__ = [SMART, MAIL]


class TokenType:
    software = SoftwareTokens()

    tokens_with_secret = [software.SMART]
