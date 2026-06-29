from __future__ import annotations
from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_v1_auth_signup_data_body import PostV1AuthSignupDataBody
from ...models.post_v1_auth_signup_files_body import PostV1AuthSignupFilesBody
from ...models.post_v1_auth_signup_json_body import PostV1AuthSignupJsonBody
from ...models.post_v1_auth_signup_response_200 import PostV1AuthSignupResponse200
from ...models.post_v1_auth_signup_response_409 import PostV1AuthSignupResponse409
from ...types import UNSET, Response


def _get_kwargs(
    *,
    body: PostV1AuthSignupJsonBody
    | PostV1AuthSignupDataBody
    | PostV1AuthSignupFilesBody
    | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v1/auth/signup",
    }

    if isinstance(body, PostV1AuthSignupJsonBody):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, PostV1AuthSignupDataBody):
        _kwargs["data"] = body.to_dict()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if isinstance(body, PostV1AuthSignupFilesBody):
        _kwargs["files"] = body.to_multipart()

        headers["Content-Type"] = "multipart/form-data; boundary=+++"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> PostV1AuthSignupResponse200 | PostV1AuthSignupResponse409 | None:
    if response.status_code == 200:
        response_200 = PostV1AuthSignupResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 409:
        response_409 = PostV1AuthSignupResponse409.from_dict(response.json())

        return response_409

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[PostV1AuthSignupResponse200 | PostV1AuthSignupResponse409]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: PostV1AuthSignupJsonBody
    | PostV1AuthSignupDataBody
    | PostV1AuthSignupFilesBody
    | Unset = UNSET,
) -> Response[PostV1AuthSignupResponse200 | PostV1AuthSignupResponse409]:
    """
    Args:
        body (PostV1AuthSignupJsonBody):
        body (PostV1AuthSignupDataBody):
        body (PostV1AuthSignupFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostV1AuthSignupResponse200 | PostV1AuthSignupResponse409]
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
    body: PostV1AuthSignupJsonBody
    | PostV1AuthSignupDataBody
    | PostV1AuthSignupFilesBody
    | Unset = UNSET,
) -> PostV1AuthSignupResponse200 | PostV1AuthSignupResponse409 | None:
    """
    Args:
        body (PostV1AuthSignupJsonBody):
        body (PostV1AuthSignupDataBody):
        body (PostV1AuthSignupFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostV1AuthSignupResponse200 | PostV1AuthSignupResponse409
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: PostV1AuthSignupJsonBody
    | PostV1AuthSignupDataBody
    | PostV1AuthSignupFilesBody
    | Unset = UNSET,
) -> Response[PostV1AuthSignupResponse200 | PostV1AuthSignupResponse409]:
    """
    Args:
        body (PostV1AuthSignupJsonBody):
        body (PostV1AuthSignupDataBody):
        body (PostV1AuthSignupFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostV1AuthSignupResponse200 | PostV1AuthSignupResponse409]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: PostV1AuthSignupJsonBody
    | PostV1AuthSignupDataBody
    | PostV1AuthSignupFilesBody
    | Unset = UNSET,
) -> PostV1AuthSignupResponse200 | PostV1AuthSignupResponse409 | None:
    """
    Args:
        body (PostV1AuthSignupJsonBody):
        body (PostV1AuthSignupDataBody):
        body (PostV1AuthSignupFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostV1AuthSignupResponse200 | PostV1AuthSignupResponse409
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed