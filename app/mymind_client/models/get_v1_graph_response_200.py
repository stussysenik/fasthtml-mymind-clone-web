from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.get_v1_graph_response_200_edges_item import (
        GetV1GraphResponse200EdgesItem,
    )
    from ..models.get_v1_graph_response_200_nodes_item import (
        GetV1GraphResponse200NodesItem,
    )


T = TypeVar("T", bound="GetV1GraphResponse200")


@_attrs_define
class GetV1GraphResponse200:
    """
    Attributes:
        nodes (list[GetV1GraphResponse200NodesItem]):
        edges (list[GetV1GraphResponse200EdgesItem]):
    """

    nodes: list[GetV1GraphResponse200NodesItem]
    edges: list[GetV1GraphResponse200EdgesItem]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        nodes = []
        for nodes_item_data in self.nodes:
            nodes_item = nodes_item_data.to_dict()
            nodes.append(nodes_item)

        edges = []
        for edges_item_data in self.edges:
            edges_item = edges_item_data.to_dict()
            edges.append(edges_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "nodes": nodes,
                "edges": edges,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.get_v1_graph_response_200_edges_item import (
            GetV1GraphResponse200EdgesItem,
        )
        from ..models.get_v1_graph_response_200_nodes_item import (
            GetV1GraphResponse200NodesItem,
        )

        d = dict(src_dict)
        nodes = []
        _nodes = d.pop("nodes")
        for nodes_item_data in _nodes:
            nodes_item = GetV1GraphResponse200NodesItem.from_dict(nodes_item_data)

            nodes.append(nodes_item)

        edges = []
        _edges = d.pop("edges")
        for edges_item_data in _edges:
            edges_item = GetV1GraphResponse200EdgesItem.from_dict(edges_item_data)

            edges.append(edges_item)

        get_v1_graph_response_200 = cls(
            nodes=nodes,
            edges=edges,
        )

        get_v1_graph_response_200.additional_properties = d
        return get_v1_graph_response_200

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
