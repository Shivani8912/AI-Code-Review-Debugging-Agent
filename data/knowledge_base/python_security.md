# Python Security Best Practices

## Preventing Code Injection
Never pass untrusted input to `eval()`, `exec()`, or `compile()`. To parse literal Python values safely, use `ast.literal_eval()`. For structured data exchange, use `json.loads()`.

## Preventing Command Injection
Avoid `os.system()`, `os.popen()`, and `subprocess.run(..., shell=True)` with dynamic strings. Pass commands as a list of arguments with `shell=False` and validate any user-supplied arguments against an allowlist.

## Preventing SQL Injection
Never build SQL queries with f-strings, `%` formatting, `.format()`, or string concatenation (`+`). Always use parameterized queries supported by your database driver (e.g., `cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))`).

## Safe Deserialization
Do not unpickle untrusted bytes with `pickle.load`/`pickle.loads` or `marshal.load`/`marshal.loads`, as they can execute arbitrary code. With PyYAML, always call `yaml.safe_load()` instead of `yaml.load()`.

## Managing Secrets and Cryptography
Never hardcode API keys, tokens, or passwords in source code. Load them from environment variables (`os.getenv`) or a dedicated secrets manager and keep `.env` out of version control. Avoid MD5 and SHA-1 for security purposes; use SHA-256/SHA-512 for integrity checks and Argon2, scrypt, or bcrypt for password hashing.

## TLS and Network Safety
Keep SSL/TLS certificate verification enabled (never leave `verify=False` in production HTTP calls). Avoid binding local-only services to `0.0.0.0`; bind to `127.0.0.1` unless external access is explicitly required.
