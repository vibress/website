# Vibress website

Source repository for the Vibress public website. The site is being prepared for review; no public deployment or domain is configured by this initial commit.

## Installing Vibress (`@vibress/cli`)

```sh
npm install -g @vibress/cli
vibress install
```

- Default installation directory: **`~/vibress-instance`**
- Default local URL: **`http://localhost:7777`** (Admin setup: **`http://localhost:7777/admin/setup`**)
- Arabic: `vibress install --lang ar`
- Setup key (interactive local terminal only): `vibress setup-token`

## التثبيت بالعربية

```sh
npm install -g @vibress/cli
vibress install --lang ar
```

> Local evaluation is distinct from production deployment. `PRODUCTION_NO_GO` and `RISK_ACCEPTANCE_NONE` remain in force.
