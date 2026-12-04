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

## Model
- `tiers` has `gold`, `silver`, `platinum` relations holding users.
- `coupon` grants `redeem_<tier>` to a tier's members; `redeem` is true if any applies.

## Authentication
Callers must send `Authorization: Bearer <OPENFGA_PRESHARED_KEY>`.
