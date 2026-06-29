from enum import Enum


class PostV1CardsJsonBodyType(str, Enum):
    ARTICLE = "article"
    AUDIO = "audio"
    BOOK = "book"
    IMAGE = "image"
    MOVIE = "movie"
    NOTE = "note"
    PRODUCT = "product"
    SOCIAL = "social"
    VIDEO = "video"

    def __str__(self) -> str:
        return str(self.value)
