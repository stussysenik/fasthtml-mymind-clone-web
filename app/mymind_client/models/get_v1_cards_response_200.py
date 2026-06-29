from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.get_v1_cards_response_200_cards_item import (
        GetV1CardsResponse200CardsItem,
    )


T = TypeVar("T", bound="GetV1CardsResponse200")


@_attrs_define
class GetV1CardsResponse200:
    """
    Attributes:
        cards (list[GetV1CardsResponse200CardsItem]):
        total (float):
    """

    cards: list[GetV1CardsResponse200CardsItem]
    total: float
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        cards = []
        for cards_item_data in self.cards:
            cards_item = cards_item_data.to_dict()
            cards.append(cards_item)

        total = self.total

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "cards": cards,
                "total": total,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.get_v1_cards_response_200_cards_item import (
            GetV1CardsResponse200CardsItem,
        )

        d = dict(src_dict)
        cards = []
        _cards = d.pop("cards")
        for cards_item_data in _cards:
            cards_item = GetV1CardsResponse200CardsItem.from_dict(cards_item_data)

            cards.append(cards_item)

        total = d.pop("total")

        get_v1_cards_response_200 = cls(
            cards=cards,
            total=total,
        )

        get_v1_cards_response_200.additional_properties = d
        return get_v1_cards_response_200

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
