# OpenFGA setup (PDP)

Runs OpenFGA with Postgres in Docker and loads a small coupon-redemption model.

## Prerequisites
- [Homebrew](https://brew.sh) (macOS package manager)
- Docker Desktop: `brew install --cask docker`, then open it once and wait until it says it is running
- FGA CLI: `brew install openfga/tap/fga`

## 1. Start OpenFGA
Settings live in a `.env` file in the **project root** (one level above this folder).
```bash
cp .env.example .env          # run from the project root
```
Open `.env` and replace both `change-me` values with the same long random string (generate one with `openssl rand -hex 32`). `.env` is git-ignored. Do not commit it.
```bash
cd openfga
docker compose --env-file ../.env up -d
docker compose ps
curl http://localhost:8080/healthz
```
Expected output of `docker compose ps`: `postgres` and `openfga` show as running (`migrate` has exited, which is normal). Expected output of `curl`: `{"status":"SERVING"}`.

Data persists in the `openfga-pgdata` Docker volume.

## 2. Load the model and sample data
From this `openfga/` folder:
```bash
set -a; source ../.env; set +a      # run this in every new terminal
fga store import --file store.fga.yaml
```
The command prints JSON. Copy the value of `store.id` (a string starting with `01`), then in `../.env` uncomment the `FGA_STORE_ID` line and paste it in. Reload with:
```bash
set -a; source ../.env; set +a
```
The ID stays valid across restarts because the data persists in Postgres. Forgot it? Run `fga store list`.

## 3. Run the tests
```bash
fga model test --tests store.fga.yaml
```
All six tests should pass.

## 4. Try a check
```bash
fga query check user:anne redeem coupon:gold-welcome     # allowed: true
fga query check user:anne redeem coupon:silver-welcome   # allowed: false
```

## Optional: Playground UI
The main instance (port 8080) has authentication on, and OpenFGA's Playground only works with authentication off. A separate local-only instance serves the UI against the same database:
```bash
docker compose --env-file ../.env --profile ui up -d openfga-ui
```
Open http://localhost:3000/playground and pick the `coupon-demo` store to see the model and tuples. Stop it with `docker compose --env-file ../.env --profile ui stop openfga-ui`.

This instance has no authentication and is bound to `127.0.0.1`. Never point ngrok at it (ports 8081 and 3000). The local Playground is also known to be unreliable in some browsers; https://play.fga.dev works without a local connection.

## Model
- `tiers` has `gold`, `silver`, `platinum` relations holding users.
- `coupon` grants `redeem_<tier>` to a tier's members; `redeem` is true if any applies.

## Expose via ngrok
```bash
ngrok http 8080
```
Callers must send `Authorization: Bearer <OPENFGA_PRESHARED_KEY>`.
