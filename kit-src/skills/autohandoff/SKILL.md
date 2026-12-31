---
name: autohandoff
description: Continuous-work mode that survives /clear. Use when the user turns it on or off or asks why a session carried on by itself.
---
# autohandoff
`/xautohandoff` turns it on, `/xstophandoff` off. `{{PY}} "{{HOME}}\tools\autohandoff.py" status` tells which it is.
While on, a new session in the same project gets the instructions again; it ends by itself after 24 hours.
