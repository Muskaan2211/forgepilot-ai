# Validation Record

The generated repository was checked before packaging with:

- Backend unit tests for health, JWT authentication, and the multi-agent workflow.
- A live FastAPI smoke test covering login, run creation, Server-Sent Events, manual approval, completion, checkpoints, and memory records.
- Python syntax compilation across the backend and sample repository.
- TypeScript/TSX strict static checking using the available local TypeScript compiler.
- JSON, shell-script, Docker Compose YAML, and GitHub Actions YAML parsing.

The generation environment could not reach external package registries, so a complete fresh `npm install` and `next build` could not be executed there. Run `./scripts/bootstrap.sh` followed by `./scripts/verify.sh` on your machine; those commands install the pinned dependencies and perform the full production build.
