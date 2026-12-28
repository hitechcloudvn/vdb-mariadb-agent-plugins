---
name: vdb-mariadb-connect
description: Connect applications and AI agents to a HiTechCloud vDB MariaDB instance securely - TLS with certificate verification, IP allow list, private VPC, read replicas and least-privilege MCP accounts for the official MariaDB AI Plugins. Use when writing connection strings, configuring mariadb-shell MCP connections, or debugging connection errors to vDB.
---

# Connecting to vDB MariaDB

Connection details (host, port, admin user, CA certificate) are shown in the customer
portal https://my.hitechcloud.vn for each service. Never guess a hostname — use the
placeholder `<your-vdb-host>` until the user provides the real one, and never print or
commit passwords.

## Checklist

1. **Network access**: the client IP must be in the service's IP allow list (`allow_ips`
   order option, editable in the portal). For app servers inside HiTechCloud, prefer the
   private VPC connection (no charge) so traffic stays off the public internet.
2. **TLS**: always connect with TLS and verify the server certificate with the CA from the
   portal.
   - mariadb client: `mariadb --host=<your-vdb-host> --user=<user> -p --ssl-ca=vdb-ca.pem --ssl-verify-server-cert`
   - Python (PyMySQL): `ssl={"ca": "vdb-ca.pem"}`
   - JDBC (MariaDB Connector/J): `jdbc:mariadb://<your-vdb-host>:3306/app?sslMode=verify-full&serverSslCert=/path/vdb-ca.pem`
   - Node (mariadb connector): `ssl: { ca: fs.readFileSync("vdb-ca.pem") }`
3. **Accounts**: one account per application and per agent. For AI agents generate a
   least-privilege account with `vdb-agent-kit grants --role readonly --db app`
   (roles: readonly, explain, migrator). Accounts get `REQUIRE SSL`,
   `MAX_USER_CONNECTIONS` and a statement timeout.
4. **Pooling**: use a connection pool; keep pool size × app instances below the account's
   `MAX_USER_CONNECTIONS` and the server's `max_connections`.
5. **Read replicas**: send read-only, lag-tolerant queries (reports, search, listing pages)
   to replica endpoints from the portal; send writes and read-your-own-writes queries to
   the primary. Check `Seconds_Behind_Master` / monitoring before relying on a replica.

## MCP connection (official MariaDB AI Plugins)

After installing the official plugin (https://github.com/mariadb/ai-plugins), add the
connection once, non-interactively, with the password from an environment variable:

```sh
export VDB_AGENT_PASSWORD='...'   # from your secret manager
mariadb-shell -- mcp setup \
  --addConnection='mariadb://mcp_ro_app@<your-vdb-host>:3306' \
  --passwordEnv=VDB_AGENT_PASSWORD --nonInteractive
```

A `mariadb://` URI requires TLS and verifies the server certificate. If the vDB CA is
not in the system trust store, install it there (or see the mariadb-shell connection
option docs for a CA file).

## Common errors

- `Host '...' is not allowed to connect` / timeout → IP not in allow list or wrong network.
- `Access denied ... (using password: YES)` → wrong password or account host pattern.
- `SSL connection is required` → client connected without TLS; add the CA options.
- `User ... has exceeded the 'max_user_connections' resource` → pool too large.
