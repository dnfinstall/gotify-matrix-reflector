
# Gotify Matrix Bot Reflector
A Gotify client that broadcast notifications to a specific Matrix Bot (user driven) thats talk to a specific Matrix user.


## Features
- Broadcast Gotify notifications to Matrix
- Filter Gotify application with notifications
- Sending Matrix messages to Gotify


## Requirements
* Gotify deployment
* Gotify Client Token
* (_Optional_) Gotify App names for watch
* Matrix user for bot
* Matrix room for bot
* (_Optional_) SSO server


## Environment Variables
To run this project, you will need to add the following environment variables.
| Variable | Default value | Description |
| -------- | ----- | ---------- |
| `GOTIFY_URL` | `127.0.0.1`  | Gotify address |
| `GOTIFY_PORT` | `80`  | Gotify port |
| `GOTIFY_WS_SEC` |  `True` | Using `WSS` or `WS` protocol for Gotify |
| `GOTIFY_HTTP_SEC` |  `True` | Using `HTTPS` or `HTTP` protocol for Gotify |
| `GOTIFY_DENY_APPS` |  `''` | List of deny Gotify Applications (empty for all apps allow). Example: `Matrix,Proxmox,Uptime-Kuma` |
| `GOTIFY_CLIENT_TOKEN` |  `''` | Click `Create Client` in Gotify |
| `GOTIFY_CLIENT_APP` |  `''` | Click `Create Application` in Gotify |
| `MATRIX_SERVER` | `''` | Matrix `homeserver` |
| `MATRIX_BOT_USER` | `''` | Bot name |
| `MATRIX_BOT_PASS` | `''` | Bot password |
| `MATRIX_ROOM_NAME` | `''` | Matrix room name |
| `SSO_SERVER` | `''` | External auth server (default - user/password authorization) |


Idea - [Raniita/gotify-telegram](https://github.com/Raniita/gotify-telegram)