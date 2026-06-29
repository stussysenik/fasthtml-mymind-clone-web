from __future__ import annotations
from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.patch_v1_cards_by_id_data_body import PatchV1CardsByIdDataBody
from ...models.patch_v1_cards_by_id_files_body import PatchV1CardsByIdFilesBody
from ...models.patch_v1_cards_by_id_json_body import PatchV1CardsByIdJsonBody
from ...models.patch_v1_cards_by_id_response_200 import PatchV1CardsByIdResponse200
from ...types import UNSET, Response


def _get_kwargs(
    id: str,
    *,
    body: PatchV1CardsByIdJsonBody
    | PatchV1CardsByIdDataBody
    | PatchV1CardsByIdFilesBody
    | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/v1/cards/{id}".format(
            id=quote(str(id), safe=""),
        ),
    }

    if isinstance(body, PatchV1CardsByIdJsonBody):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, PatchV1CardsByIdDataBody):
        _kwargs["data"] = body.to_dict()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, PatchV1CardsByIdFilesBody):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data; boundary=+++"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> PatchV1CardsByIdResponse200 | None:
    if response.status_code == 200:
        response_200 = PatchV1CardsByIdResponse200.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[PatchV1CardsByIdResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PatchV1CardsByIdJsonBody
    | PatchV1CardsByIdDataBody
    | PatchV1CardsByIdFilesBody
    | Unset = UNSET,
) -> Response[PatchV1CardsByIdResponse200]:
    """
    Args:
        id (str):
        body (PatchV1CardsByIdJsonBody):
        body (PatchV1CardsByIdDataBody):
        body (PatchV1CardsByIdFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PatchV1CardsByIdResponse200]
    """

    kwargs = _get_kwargs(
        id=id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PatchV1CardsByIdJsonBody
    | PatchV1CardsByIdDataBody
    | PatchV1CardsByIdFilesBody
    | Unset = UNSET,
) -> PatchV1CardsByIdResponse200 | None:
    """
    Args:
        id (str):
        body (PatchV1CardsByIdJsonBody):
        body (PatchV1CardsByIdDataBody):
        body (PatchV1CardsByIdFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PatchV1CardsByIdResponse200
    """

    return sync_detailed(
        id=id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PatchV1CardsByIdJsonBody
    | PatchV1CardsByIdDataBody
    | PatchV1CardsByIdFilesBody
    | Unset = UNSET,
) -> Response[PatchV1CardsByIdResponse200]:
    """
    Args:
        id (str):
        body (PatchV1CardsByIdJsonBody):
        body (PatchV1CardsByIdDataBody):
        body (PatchV1CardsByIdFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PatchV1CardsByIdResponse200]
    """

    kwargs = _get_kwargs(
        id=id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PatchV1CardsByIdJsonBody
    | PatchV1CardsByIdDataBody
    | PatchV1CardsByIdFilesBody
    | Unset = UNSET,
) -> PatchV1CardsByIdResponse200 | None:
    """
    Args:
        id (str):
        body (PatchV1CardsByIdJsonBody):
        body (PatchV1CardsByIdDataBody):
        body (PatchV1CardsByIdFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PatchV1CardsByIdResponse200
    """

    return (
        await asyncio_detailed(
            id=id,
            client=client,
            body=body,
        )
    ).parsed