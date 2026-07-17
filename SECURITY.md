# Security policy

Do not commit `.env`, OAuth secrets, API keys, database passwords, or exported trace payloads. Rotate the default JWT secret before any non-local deployment. The GitHub OAuth flow uses state and PKCE, requests minimal demo scopes, and stores the app JWT in an HTTP-only cookie.

Report vulnerabilities through a private GitHub security advisory rather than a public issue.
