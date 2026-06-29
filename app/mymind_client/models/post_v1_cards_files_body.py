from __future__ import annotations

import json
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..models.post_v1_cards_files_body_type import PostV1CardsFilesBodyType
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.post_v1_cards_files_body_metadata import PostV1CardsFilesBodyMetadata


T = TypeVar("T", bound="PostV1CardsFilesBody")


@_attrs_define
class PostV1CardsFilesBody:
    """
    Attributes:
        type_ (PostV1CardsFilesBodyType):
        url (None | str | Unset):
        title (None | str | Unset):
        content (None | str | Unset):
        image_url (None | str | Unset):
        metadata (PostV1CardsFilesBodyMetadata | Unset):
    """

    type_: PostV1CardsFilesBodyType
    url: None | str | Unset = UNSET
    title: None | str | Unset = UNSET
    content: None | str | Unset = UNSET
    image_url: None | str | Unset = UNSET
    metadata: PostV1CardsFilesBodyMetadata | Unset = UNSET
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

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        files.append(("type", (None, str(self.type_.value).encode(), "text/plain")))

        if not isinstance(self.url, Unset):
            if isinstance(self.url, str):
                files.append(("url", (None, str(self.url).encode(), "text/plain")))
            else:
                files.append(("url", (None, str(self.url).encode(), "text/plain")))

        if not isinstance(self.title, Unset):
            if isinstance(self.title, str):
                files.append(("title", (None, str(self.title).encode(), "text/plain")))
            else:
                files.append(("title", (None, str(self.title).encode(), "text/plain")))

        if not isinstance(self.content, Unset):
            if isinstance(self.content, str):
                files.append(
                    ("content", (None, str(self.content).encode(), "text/plain"))
                )
            else:
                files.append(
                    ("content", (None, str(self.content).encode(), "text/plain"))
                )

        if not isinstance(self.image_url, Unset):
            if isinstance(self.image_url, str):
                files.append(
                    ("image_url", (None, str(self.image_url).encode(), "text/plain"))
                )
            else:
                files.append(
                    ("image_url", (None, str(self.image_url).encode(), "text/plain"))
                )

        if not isinstance(self.metadata, Unset):
            files.append(
                (
                    "metadata",
                    (
                        None,
                        json.dumps(self.metadata.to_dict()).encode(),
                        "application/json",
                    ),
                )
            )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.post_v1_cards_files_body_metadata import (
            PostV1CardsFilesBodyMetadata,
        )

        d = dict(src_dict)
        type_ = PostV1CardsFilesBodyType(d.pop("type"))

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
        metadata: PostV1CardsFilesBodyMetadata | Unset
        if isinstance(_metadata, Unset):
            metadata = UNSET
        else:
            metadata = PostV1CardsFilesBodyMetadata.from_dict(_metadata)

        post_v1_cards_files_body = cls(
            type_=type_,
            url=url,
            title=title,
            content=content,
            image_url=image_url,
            metadata=metadata,
        )

        post_v1_cards_files_body.additional_properties = d
        return post_v1_cards_files_body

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
