from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.get_v1_search_response_200_cards_item_type import (
    GetV1SearchResponse200CardsItemType,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.get_v1_search_response_200_cards_item_metadata import (
        GetV1SearchResponse200CardsItemMetadata,
    )


T = TypeVar("T", bound="GetV1SearchResponse200CardsItem")


@_attrs_define
class GetV1SearchResponse200CardsItem:
    """
    Attributes:
        id (str):
        user_id (str):
        type_ (GetV1SearchResponse200CardsItemType):
        tags (list[str]):
        metadata (GetV1SearchResponse200CardsItemMetadata):
        created_at (str):
        updated_at (str):
        title (None | str | Unset):
        content (None | str | Unset):
        url (None | str | Unset):
        image_url (None | str | Unset):
        embedding (list[float] | None | Unset):
        deleted_at (None | str | Unset):
        archived_at (None | str | Unset):
        enrichment_status (str | Unset):
    """

    id: str
    user_id: str
    type_: GetV1SearchResponse200CardsItemType
    tags: list[str]
    metadata: GetV1SearchResponse200CardsItemMetadata
    created_at: str
    updated_at: str
    title: None | str | Unset = UNSET
    content: None | str | Unset = UNSET
    url: None | str | Unset = UNSET
    image_url: None | str | Unset = UNSET
    embedding: list[float] | None | Unset = UNSET
    deleted_at: None | str | Unset = UNSET
    archived_at: None | str | Unset = UNSET
    enrichment_status: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        user_id = self.user_id

        type_ = self.type_.value

        tags = self.tags

        metadata = self.metadata.to_dict()

        created_at = self.created_at

        updated_at = self.updated_at

        title: None | str | Unset
        if isinstance(self.title, Unset):
            title = UNSET
        else:
            title = self.title

        content: None | str | Unset
        if isinstance(self.content, Unset):
            content = UNSET
        else:
            content = self.content

        url: None | str | Unset
        if isinstance(self.url, Unset):
            url = UNSET
        else:
            url = self.url

        image_url: None | str | Unset
        if isinstance(self.image_url, Unset):
            image_url = UNSET
        else:
            image_url = self.image_url

        embedding: list[float] | None | Unset
        if isinstance(self.embedding, Unset):
            embedding = UNSET
        elif isinstance(self.embedding, list):
            embedding = self.embedding

        else:
            embedding = self.embedding

        deleted_at: None | str | Unset
        if isinstance(self.deleted_at, Unset):
            deleted_at = UNSET
        else:
            deleted_at = self.deleted_at

        archived_at: None | str | Unset
        if isinstance(self.archived_at, Unset):
            archived_at = UNSET
        else:
            archived_at = self.archived_at

        enrichment_status = self.enrichment_status

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "user_id": user_id,
                "type": type_,
                "tags": tags,
                "metadata": metadata,
                "created_at": created_at,
                "updated_at": updated_at,
            }
        )
        if title is not UNSET:
            field_dict["title"] = title
        if content is not UNSET:
            field_dict["content"] = content
        if url is not UNSET:
            field_dict["url"] = url
        if image_url is not UNSET:
            field_dict["image_url"] = image_url
        if embedding is not UNSET:
            field_dict["embedding"] = embedding
        if deleted_at is not UNSET:
            field_dict["deleted_at"] = deleted_at
        if archived_at is not UNSET:
            field_dict["archived_at"] = archived_at
        if enrichment_status is not UNSET:
            field_dict["enrichment_status"] = enrichment_status

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.get_v1_search_response_200_cards_item_metadata import (
            GetV1SearchResponse200CardsItemMetadata,
        )

        d = dict(src_dict)
        id = d.pop("id")

        user_id = d.pop("user_id")

        type_ = GetV1SearchResponse200CardsItemType(d.pop("type"))

        tags = cast(list[str], d.pop("tags"))

        metadata = GetV1SearchResponse200CardsItemMetadata.from_dict(d.pop("metadata"))

        created_at = d.pop("created_at")

        updated_at = d.pop("updated_at")

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        def _parse_content(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        content = _parse_content(d.pop("content", UNSET))

        def _parse_url(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        url = _parse_url(d.pop("url", UNSET))

        def _parse_image_url(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        image_url = _parse_image_url(d.pop("image_url", UNSET))

        def _parse_embedding(data: object) -> list[float] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                embedding_type_0 = cast(list[float], data)

                return embedding_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[float] | None | Unset, data)

        embedding = _parse_embedding(d.pop("embedding", UNSET))

        def _parse_deleted_at(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        deleted_at = _parse_deleted_at(d.pop("deleted_at", UNSET))

        def _parse_archived_at(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        archived_at = _parse_archived_at(d.pop("archived_at", UNSET))

        enrichment_status = d.pop("enrichment_status", UNSET)

        get_v1_search_response_200_cards_item = cls(
            id=id,
            user_id=user_id,
            type_=type_,
            tags=tags,
            metadata=metadata,
            created_at=created_at,
            updated_at=updated_at,
            title=title,
            content=content,
            url=url,
            image_url=image_url,
            embedding=embedding,
            deleted_at=deleted_at,
            archived_at=archived_at,
            enrichment_status=enrichment_status,
        )

        get_v1_search_response_200_cards_item.additional_properties = d
        return get_v1_search_response_200_cards_item

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
