from settings import config
import logging
import asyncio
import websockets
import json
import signal
import sys
import asyncio
from nio import (
    AsyncClient,
    AsyncClientConfig,
    MatrixRoom,
    InviteMemberEvent,
    Event,
    RoomMessageText,
    JoinResponse,
    SyncResponse,
    JoinError,
    LoginError,
    SyncError,
    ProfileGetAvatarResponse,
    UploadResponse,
)
from oidc import get_login_token
from typing import cast, Any
import requests
import os


def sigterm_handler(sig, frame):
    logging.info(f"Received signal {sig}. Exiting gracefully...")
    sys.exit(0)


signal.signal(signal.SIGTERM, sigterm_handler)


async def message_handler(websocket, bot: AsyncClient) -> None:
    async for message in websocket:
        message = json.loads(message)
        logging.info(f"Gotify message: {message}")

        if not config.GOTIFY_DENY_APPS or not any(
            sub in message["title"] for sub in config.GOTIFY_DENY_APPS.split(",")
        ):
            for room_id, room in bot.rooms.items():
                if room.name and room.name.strip() == config.MATRIX_ROOM_NAME:
                    logging.info(
                        f"Sending message to Matrix room[{room.name}]: [{message["title"]}] {message["message"]}"
                    )
                    await bot.room_send(
                        room_id=room_id,
                        message_type="m.room.message",
                        content={
                            "msgtype": "m.text",
                            "body": f"🚀 {message["title"]}\n{message["message"]}",
                        },
                        ignore_unverified_devices=True,
                    )
                    break


async def websocket_gotify(bot: AsyncClient) -> None:
    logging.info("Starting Gotify Websocket...")
    websocket_resource_url = f"{"wss" if config.GOTIFY_WS_SEC else "ws"}://{config.GOTIFY_URL}:{config.GOTIFY_PORT}/stream?token={config.GOTIFY_CLIENT_TOKEN}"
    async with websockets.connect(websocket_resource_url, open_timeout=60) as websocket:
        logging.info(
            f"Connected to Gotify Websocket: {config.GOTIFY_URL}:{config.GOTIFY_PORT}"
        )
        await message_handler(websocket, bot)


async def set_avatar(bot: AsyncClient):
    avatar_file = "avatar.jpg"

    if not os.path.exists(avatar_file):
        logging.info(f"Avatar file '{avatar_file}' not found.")
        return

    logging.info("Checking current bot profile...")
    response = await bot.get_avatar(bot.user_id)

    mxc = None
    if isinstance(response, ProfileGetAvatarResponse):
        mxc = response.avatar_url

    if mxc:
        logging.info(f"Avatar already exists on server: {mxc}")
        return
    else:
        logging.info("No avatar found. Preparing local file upload...")
        with open(avatar_file, "rb") as f:
            upload_resp, _ = await bot.upload(
                data_provider=f, content_type="image/jpg", filename=avatar_file
            )

            if isinstance(upload_resp, UploadResponse):
                mxc = upload_resp.content_uri
                logging.info(f"Uploaded successfully! Generated URI: {mxc}")

                await bot.set_avatar(mxc)
                logging.info("Profile updated with the new avatar.")
            else:
                logging.info(f"Failed to upload asset: {upload_resp.message}")


async def start_bot(bot: AsyncClient):

    async def invite_handler(room: MatrixRoom, event: Event):
        logging.info(f"Auto-joining: {room.room_id}")
        response = await bot.join(room.room_id)
        if isinstance(response, JoinResponse):
            logging.info(f"Successfully joined room: {room.room_id}")
        elif isinstance(response, JoinError):
            logging.error(f"Failed to join room: {response.message}")
            raise Exception(f"Failed to join room")

    async def message_handler(room: MatrixRoom, event: Event):
        """Reflect the user message to Gotify."""
        if event.sender == config.MATRIX_BOT_ID.lower():
            return

        url = f"{"https" if config.GOTIFY_HTTP_SEC else "http"}://{config.GOTIFY_URL}:{config.GOTIFY_PORT}/message?token={config.GOTIFY_CLIENT_APP}"
        resp = requests.post(
            url,
            json={
                "message": event.body,
                "priority": 10,
                "title": "Matrix",
            },
        )

        logging.info(f"Gotify Notification Sent!. Response: {resp}")

    bot.add_event_callback(invite_handler, cast(Any, InviteMemberEvent))

    if config.SSO_SERVER:
        logging.info("Starting OIDC authentication loop...")
        try:
            login_token = get_login_token()
        except Exception:
            logging.error(f"Failed authentication")
            raise

        login_response = await bot.login(token=login_token, device_name="Bot Device")
    else:
        login_response = await bot.login(
            password=config.MATRIX_BOT_PASS, device_name="Bot Device"
        )

    if isinstance(login_response, LoginError):
        raise Exception(f"Failed matrix login: {login_response.message}")

    logging.info(f"Login: {config.MATRIX_BOT_USER}")

    await set_avatar(bot)

    # skip history
    sync_history = await bot.sync(timeout=30000, full_state=True)
    if isinstance(sync_history, SyncResponse):
        logging.info(f"Successfully sync {config.MATRIX_SERVER}, skip history")
        bot.next_batch = sync_history.next_batch
    elif isinstance(sync_history, SyncError):
        logging.error(f"Failed get history from room, {sync_history.message}")

    bot.add_event_callback(message_handler, RoomMessageText)

    logging.info("Bot is online and listening...")
    await bot.sync_forever(timeout=30000, full_state=True)


async def main() -> None:
    KEYS_STORE_PATH = "./crypto_store/"

    if not os.path.exists(KEYS_STORE_PATH):
        os.makedirs(KEYS_STORE_PATH)

    bot = AsyncClient(
        config.MATRIX_SERVER,
        config.MATRIX_BOT_ID,
        store_path=KEYS_STORE_PATH,
        config=AsyncClientConfig(encryption_enabled=True),
    )

    gotify_task = asyncio.create_task(
        websocket_gotify(
            bot,
        )
    )
    bot_task = asyncio.create_task(
        start_bot(
            bot,
        )
    )

    try:
        await asyncio.gather(gotify_task, bot_task)
    finally:
        if bot.logged_in:
            await bot.logout()
        await bot.close()
        logging.info("Bot is offline...")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Bot stopped by user")
