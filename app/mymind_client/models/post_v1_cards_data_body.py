from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.post_v1_cards_data_body_type import PostV1CardsDataBodyType
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.post_v1_cards_data_body_metadata import PostV1CardsDataBodyMetadata


T = TypeVar("T", bound="PostV1CardsDataBody")


@_attrs_define
class PostV1CardsDataBody:
    """
    Attributes:
        type_ (PostV1CardsDataBodyType):
        url (None | str | Unset):
        title (None | str | Unset):
        content (None | str | Unset):
        image_url (None | str | Unset):
        metadata (PostV1CardsDataBodyMetadata | Unset):
    """

    type_: PostV1CardsDataBodyType
    url: None | str | Unset = UNSET
    title: None | str | Unset = UNSET
    content: None | str | Unset = UNSET
    image_url: None | str | Unset = UNSET
    metadata: PostV1CardsDataBodyMetadata | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        type_ = self.type_.value

        url: None | str | Unset
        if isinstance(self.url, Unset):
            url = UNSET
        else:
            url = self.url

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

        image_url: None | str | Unset
        if isinstance(self.image_url, Unset):
            image_url = UNSET
        else:
            image_url = self.image_url

        metadata: dict[str, Any] | Unset = UNSET
        if not isinstance(self.metadata, Unset):
            metadata = self.metadata.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "type": type_,
            }
        )
        if url is not UNSET:
            field_dict["url"] = url
        if title is not UNSET:
            field_dict["title"] = title
        if content is not UNSET:
            field_dict["content"] = content
        if image_url is not UNSET:
            field_dict["image_url"] = image_url
        if metadata is not UNSET:
            field_dict["metadata"] = metadata

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.post_v1_cards_data_body_metadata import (
            PostV1CardsDataBodyMetadata,
        )

        d = dict(src_dict)
        type_ = PostV1CardsDataBodyType(d.pop("type"))

        def _parse_url(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        url = _parse_url(d.pop("url", UNSET))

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

        def _parse_image_url(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        image_url = _parse_image_url(d.pop("image_url", UNSET))

        _metadata = d.pop("metadata", UNSET)
        metadata: PostV1CardsDataBodyMetadata | Unset
        if isinstance(_metadata, Unset):
            metadata = UNSET
        else:
            metadata = PostV1CardsDataBodyMetadata.from_dict(_metadata)

        post_v1_cards_data_body = cls(
            type_=type_,
            url=url,
            title=title,
            content=content,
            image_url=image_url,
            metadata=metadata,
        )

        post_v1_cards_data_body.additional_properties = d
        return post_v1_cards_data_body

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
