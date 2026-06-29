# Spec Delta: auth-session

## ADDED Requirements

### Requirement: Signup and signin via the API
The app SHALL offer signup and signin that POST credentials to the API's
`/v1/auth/signup` and `/v1/auth/signin` routes and receive a native SurrealDB JWT.
The app SHALL NOT mint or validate tokens itself.

#### Scenario: Successful signin
- **WHEN** a user submits valid credentials on the signin form
- **THEN** the app calls `POST /v1/auth/signin`, receives `{token}`, establishes a
  session, and redirects to the wall

#### Scenario: Rejected credentials
- **WHEN** the API responds 401 (signin) or 409 (signup)
- **THEN** the app re-renders the form with an error and establishes no session

### Requirement: Token held in a server session behind an HttpOnly cookie
The minted JWT SHALL be stored in a server-side session keyed by an `HttpOnly`,
`Secure`, `SameSite` cookie, and SHALL NOT be exposed to client-side JavaScript.

#### Scenario: Token is not readable by client JS
- **WHEN** an authenticated session is inspected in the browser
- **THEN** the JWT is not present in client-accessible storage and the session
  cookie is `HttpOnly`

#### Scenario: Authenticated request carries the token
- **WHEN** an authenticated user triggers any card/search/graph operation
- **THEN** the underlying API request includes `Authorization: Bearer <jwt>`

### Requirement: Fail closed without a valid token
When no valid token is present, the app SHALL NOT issue a data request and SHALL
redirect the user to signin.

#### Scenario: Protected route without a session
- **WHEN** an unauthenticated request hits a protected route
- **THEN** the app redirects to `/login` and issues no API data request

#### Scenario: Logout clears the session
- **WHEN** the user logs out
- **THEN** the session and its cookie are cleared and the next protected request
  redirects to signin
