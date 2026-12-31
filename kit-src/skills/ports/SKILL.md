---
name: ports
description: Port numbers for programs on this PC. Use before choosing, changing or troubleshooting any port.
---
# ports
One block of 10 per program from the list of this PC: X0 = Web, X1 = API, X2-X9 for the same program.
- `{{PY}} "{{HOME}}\tools\port_registry.py" list | claim --project <name> | ports --project <name>`
- Never a framework default (3000, 5173, 8080), a copied number or a port from memory.
- One literal per port, in the project's `.env`; code, scripts and docs read it from there.
- Bind to 127.0.0.1 unless the user asks for access from other machines.
- Tests take port 0 and let Windows choose.
