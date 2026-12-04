# Cerbos setup (second PDP)

Runs the open-source Cerbos PDP in Docker with one policy: a coupon can only be redeemed from Argentina.
OpenFGA decides *who is entitled* to a coupon. Cerbos decides *where it can be redeemed*.

## Prerequisites
- Docker Desktop running (same as the OpenFGA setup)

## Start
```bash
cd cerbos
docker compose up -d
curl http://localhost:3592/_cerbos/health
```
Expected output: `{"status":"SERVING"}`.

Ports: HTTP `3592` (AuthZEN endpoints), gRPC `3593`. These do not clash with OpenFGA (8080, 8081, 3000).

## Policy
`policies/coupon.yaml`: `redeem` on a `coupon` is allowed only if the principal's `country` attribute is `AR`.

Edit the file, then restart to reload: `docker compose restart`.

## Try it (AuthZEN)
```bash
curl -s -X POST http://localhost:3592/access/v1/evaluation -H 'content-type: application/json' -d '{
  "subject":  {"type": "user", "id": "anne", "properties": {"country": "AR"}},
  "action":   {"name": "redeem"},
  "resource": {"type": "coupon", "id": "gold-welcome"}
}'
```
Expected output: `{"decision":true}`. With `"country": "US"` it returns `{"decision":false}`.

## How AuthZEN maps to Cerbos
- `subject.type/id` becomes the Cerbos principal, `resource.type/id` the resource kind and ID, `action.name` the action.
- `subject.properties` becomes the principal's attributes (`request.principal.attr.*` in policies).
- The AuthZEN `context` field is **not** visible to this policy in testing. Send facts like `country` in `subject.properties`.

## Discovery
```bash
curl http://localhost:3592/.well-known/authzen-configuration
```
Lists the evaluation and batch evaluation endpoints. Unlike OpenFGA, there is no store ID in the path.

## Security note
Cerbos has no authentication on this API by default. Keep it on `localhost`, and do not expose it with ngrok without adding protection in front of it.
