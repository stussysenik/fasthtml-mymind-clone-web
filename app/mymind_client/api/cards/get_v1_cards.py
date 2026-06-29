from __future__ import annotations
from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_v1_cards_response_200 import GetV1CardsResponse200
from ...models.get_v1_cards_view import GetV1CardsView
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    view: GetV1CardsView | Unset = UNSET,
    type_: str | Unset = UNSET,
    tag: str | Unset = UNSET,
    limit: float | str | Unset = "50",
    offset: float | str | Unset = "0",
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_view: str | Unset = UNSET
    if not isinstance(view, Unset):
        json_view = view.value

    params["view"] = json_view

    params["type"] = type_

    params["tag"] = tag

    json_limit: float | str | Unset
    if isinstance(limit, Unset):
        json_limit = UNSET
    else:
        json_limit = limit
    params["limit"] = json_limit

    json_offset: float | str | Unset
    if isinstance(offset, Unset):
        json_offset = UNSET
    else:
        json_offset = offset
    params["offset"] = json_offset

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v1/cards/",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> GetV1CardsResponse200 | None:
    if response.status_code == 200:
        response_200 = GetV1CardsResponse200.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[GetV1CardsResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    view: GetV1CardsView | Unset = UNSET,
    type_: str | Unset = UNSET,
    tag: str | Unset = UNSET,
    limit: float | str | Unset = "50",
    offset: float | str | Unset = "0",
) -> Response[GetV1CardsResponse200]:
    """
    Args:
        view (GetV1CardsView | Unset):
        type_ (str | Unset):
        tag (str | Unset):
        limit (float | str | Unset):  Default: '50'.
        offset (float | str | Unset):  Default: '0'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetV1CardsResponse200]
    """

    kwargs = _get_kwargs(
        view=view,
        type_=type_,
        tag=tag,
        limit=limit,
        offset=offset,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    view: GetV1CardsView | Unset = UNSET,
    type_: str | Unset = UNSET,
    tag: str | Unset = UNSET,
    limit: float | str | Unset = "50",
    offset: float | str | Unset = "0",
) -> GetV1CardsResponse200 | None:
    """
    Args:
        view (GetV1CardsView | Unset):
        type_ (str | Unset):
        tag (str | Unset):
        limit (float | str | Unset):  Default: '50'.
        offset (float | str | Unset):  Default: '0'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetV1CardsResponse200
    """

    return sync_detailed(
        client=client,
        view=view,
        type_=type_,
        tag=tag,
        limit=limit,
        offset=offset,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    view: GetV1CardsView | Unset = UNSET,
    type_: str | Unset = UNSET,
    tag: str | Unset = UNSET,
    limit: float | str | Unset = "50",
    offset: float | str | Unset = "0",
) -> Response[GetV1CardsResponse200]:
    """
    Args:
        view (GetV1CardsView | Unset):
        type_ (str | Unset):
        tag (str | Unset):
        limit (float | str | Unset):  Default: '50'.
        offset (float | str | Unset):  Default: '0'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetV1CardsResponse200]
    """

    kwargs = _get_kwargs(
        view=view,
        type_=type_,
        tag=tag,
        limit=limit,
        offset=offset,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    view: GetV1CardsView | Unset = UNSET,
    type_: str | Unset = UNSET,
    tag: str | Unset = UNSET,
    limit: float | str | Unset = "50",
    offset: float | str | Unset = "0",
) -> GetV1CardsResponse200 | None:
    """
    Args:
        view (GetV1CardsView | Unset):
        type_ (str | Unset):
        tag (str | Unset):
        limit (float | str | Unset):  Default: '50'.
        offset (float | str | Unset):  Default: '0'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetV1CardsResponse200
    """

    return (
        await asyncio_detailed(
            client=client,
            view=view,
            type_=type_,
            tag=tag,
            limit=limit,
            offset=offset,
        )
    ).parsed