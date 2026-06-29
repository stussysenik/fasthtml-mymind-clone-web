from __future__ import annotations
from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_v1_auth_signin_data_body import PostV1AuthSigninDataBody
from ...models.post_v1_auth_signin_files_body import PostV1AuthSigninFilesBody
from ...models.post_v1_auth_signin_json_body import PostV1AuthSigninJsonBody
from ...models.post_v1_auth_signin_response_200 import PostV1AuthSigninResponse200
from ...models.post_v1_auth_signin_response_401 import PostV1AuthSigninResponse401
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: PostV1AuthSigninJsonBody
    | PostV1AuthSigninDataBody
    | PostV1AuthSigninFilesBody
    | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v1/auth/signin",
    }

    if isinstance(body, PostV1AuthSigninJsonBody):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, PostV1AuthSigninDataBody):
        _kwargs["data"] = body.to_dict()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, PostV1AuthSigninFilesBody):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data; boundary=+++"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> PostV1AuthSigninResponse200 | PostV1AuthSigninResponse401 | None:
    if response.status_code == 200:
        response_200 = PostV1AuthSigninResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 401:
        response_401 = PostV1AuthSigninResponse401.from_dict(response.json())

        return response_401

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[PostV1AuthSigninResponse200 | PostV1AuthSigninResponse401]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: PostV1AuthSigninJsonBody
    | PostV1AuthSigninDataBody
    | PostV1AuthSigninFilesBody
    | Unset = UNSET,
) -> Response[PostV1AuthSigninResponse200 | PostV1AuthSigninResponse401]:
    """
    Args:
        body (PostV1AuthSigninJsonBody):
        body (PostV1AuthSigninDataBody):
        body (PostV1AuthSigninFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostV1AuthSigninResponse200 | PostV1AuthSigninResponse401]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    body: PostV1AuthSigninJsonBody
    | PostV1AuthSigninDataBody
    | PostV1AuthSigninFilesBody
    | Unset = UNSET,
) -> PostV1AuthSigninResponse200 | PostV1AuthSigninResponse401 | None:
    """
    Args:
        body (PostV1AuthSigninJsonBody):
        body (PostV1AuthSigninDataBody):
        body (PostV1AuthSigninFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostV1AuthSigninResponse200 | PostV1AuthSigninResponse401
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: PostV1AuthSigninJsonBody
    | PostV1AuthSigninDataBody
    | PostV1AuthSigninFilesBody
    | Unset = UNSET,
) -> Response[PostV1AuthSigninResponse200 | PostV1AuthSigninResponse401]:
    """
    Args:
        body (PostV1AuthSigninJsonBody):
        body (PostV1AuthSigninDataBody):
        body (PostV1AuthSigninFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostV1AuthSigninResponse200 | PostV1AuthSigninResponse401]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: PostV1AuthSigninJsonBody
    | PostV1AuthSigninDataBody
    | PostV1AuthSigninFilesBody
    | Unset = UNSET,
) -> PostV1AuthSigninResponse200 | PostV1AuthSigninResponse401 | None:
    """
    Args:
        body (PostV1AuthSigninJsonBody):
        body (PostV1AuthSigninDataBody):
        body (PostV1AuthSigninFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostV1AuthSigninResponse200 | PostV1AuthSigninResponse401
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed