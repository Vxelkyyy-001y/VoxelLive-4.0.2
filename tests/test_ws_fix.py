import asyncio
import pathlib
import sys
import threading
import unittest

PYTHON_DIR = pathlib.Path(__file__).resolve().parents[1] / "app" / "src" / "main" / "python"
if str(PYTHON_DIR) not in sys.path:
    sys.path.insert(0, str(PYTHON_DIR))

import ws_fix


class FakeTransport:
    def __init__(self, on_abort=None):
        self.aborted = False
        self._on_abort = on_abort

    def abort(self):
        self.aborted = True
        if self._on_abort is not None:
            self._on_abort()


class FakeSocket:
    def __init__(self, wait_for_close=False):
        self.closed_event = asyncio.Event()
        self.close_code = None
        self.close_reason = ""
        self.transport = FakeTransport(self.closed_event.set)
        self.wait_for_close = wait_for_close

    async def close(self, code=1000, reason=""):
        self.close_code = code
        self.close_reason = reason
        if not self.wait_for_close:
            self.closed_event.set()

    async def wait_closed(self):
        await self.closed_event.wait()


class SimpleFakeServer:
    def __init__(self, bind_host, active_user_id="user-1"):
        self.MC_HOST = bind_host
        self.ACTIVE_USER_ID = active_user_id
        self.state = {"minecraft_connected": False}
        self.state_lock = threading.RLock()
        self.mc_socket = None
        self.serve_kwargs = None

        async def minecraft_handler(websocket, *args):
            self.mc_socket = websocket
            websocket.close_code = 1000
            return "connected"

        def serve(*args, **kwargs):
            self.serve_kwargs = kwargs
            return "server-started"

        self.minecraft_handler = minecraft_handler
        self.serve = serve


class StatefulFakeServer(SimpleFakeServer):
    def __init__(self):
        super().__init__("127.0.0.1")
        self.already_connected = False
        self.started_sockets = []
        self.rejected_connections = 0
        self.raise_on_next_close = False

        async def minecraft_handler(websocket, *args):
            if self.already_connected:
                self.rejected_connections += 1
                await websocket.close(code=1008, reason="connection already active")
                return "rejected"
            self.already_connected = True
            self.mc_socket = websocket
            self.state["minecraft_connected"] = True
            self.started_sockets.append(websocket)
            try:
                await websocket.wait_closed()
                if self.raise_on_next_close:
                    self.raise_on_next_close = False
                    raise RuntimeError("simulated legacy close error")
                return "connected"
            finally:
                self.mc_socket = None
                self.state["minecraft_connected"] = False
                self.already_connected = False

        self.minecraft_handler = minecraft_handler


class MinecraftWebSocketReconnectTests(unittest.TestCase):
    def test_new_connection_closes_stale_socket_before_backend_handler(self):
        server = SimpleFakeServer("0.0.0.0")
        stale_socket = FakeSocket()
        server.mc_socket = stale_socket
        ws_fix.apply(server)
        new_socket = FakeSocket()

        result = asyncio.run(server.minecraft_handler(new_socket))

        self.assertEqual(result, "connected")
        self.assertEqual(stale_socket.close_code, 1000)
        self.assertFalse(stale_socket.transport.aborted)
        self.assertIs(server.mc_socket, new_socket)
        self.assertEqual(server.voxellive_ws_diagnostics["handshake_count"], 1)
        self.assertEqual(server.voxellive_ws_diagnostics["reconnect_attempts"], 1)
        self.assertEqual(server.voxellive_ws_diagnostics["reconnect_successes"], 1)

    def test_loopback_connection_still_works(self):
        server = SimpleFakeServer("127.0.0.1")
        ws_fix.apply(server)
        new_socket = FakeSocket()

        result = asyncio.run(server.minecraft_handler(new_socket))

        self.assertEqual(result, "connected")
        self.assertIs(server.mc_socket, new_socket)

    def test_unauthenticated_connection_does_not_replace_socket(self):
        server = SimpleFakeServer("0.0.0.0", active_user_id=None)
        stale_socket = FakeSocket()
        server.mc_socket = stale_socket
        ws_fix.apply(server)
        new_socket = FakeSocket()

        asyncio.run(server.minecraft_handler(new_socket))

        self.assertIsNone(stale_socket.close_code)
        self.assertFalse(stale_socket.transport.aborted)
        self.assertIs(server.mc_socket, new_socket)

    def test_previous_handler_exception_does_not_reject_new_connection(self):
        async def scenario():
            server = StatefulFakeServer()
            server.raise_on_next_close = True
            ws_fix.apply(server)
            first_socket = FakeSocket()
            second_socket = FakeSocket()

            first_task = asyncio.create_task(server.minecraft_handler(first_socket))
            for _ in range(30):
                if server.already_connected:
                    break
                await asyncio.sleep(0)

            second_task = asyncio.create_task(server.minecraft_handler(second_socket))
            with self.assertRaisesRegex(RuntimeError, "simulated legacy close error"):
                await asyncio.wait_for(first_task, timeout=2)

            for _ in range(30):
                if len(server.started_sockets) == 2:
                    break
                await asyncio.sleep(0)

            self.assertEqual(len(server.started_sockets), 2)
            self.assertEqual(server.rejected_connections, 0)
            self.assertTrue(server.already_connected)
            self.assertEqual(
                server.voxellive_ws_diagnostics["last_previous_handler_error"],
                "RuntimeError",
            )

            await second_socket.close()
            await asyncio.wait_for(second_task, timeout=2)
            self.assertFalse(server.already_connected)

        asyncio.run(scenario())

    def test_ping_timeout_is_preserved(self):
        server = SimpleFakeServer("0.0.0.0")
        ws_fix.apply(server)

        result = server.serve("0.0.0.0", 6464, ping_timeout=10)

        self.assertEqual(result, "server-started")
        self.assertEqual(server.serve_kwargs["ping_timeout"], 60)

    def test_reconnect_waits_for_previous_handler_cleanup(self):
        async def scenario():
            server = StatefulFakeServer()
            ws_fix.apply(server)
            first_socket = FakeSocket()
            second_socket = FakeSocket()

            first_task = asyncio.create_task(server.minecraft_handler(first_socket))
            for _ in range(30):
                if server.already_connected:
                    break
                await asyncio.sleep(0)

            self.assertTrue(server.already_connected)
            self.assertEqual(len(server.started_sockets), 1)

            second_task = asyncio.create_task(server.minecraft_handler(second_socket))
            await asyncio.wait_for(first_task, timeout=2)

            self.assertEqual(first_socket.close_code, 1000)
            self.assertFalse(server.already_connected)
            self.assertFalse(server.state["minecraft_connected"])

            for _ in range(30):
                if len(server.started_sockets) == 2:
                    break
                await asyncio.sleep(0)

            self.assertEqual(len(server.started_sockets), 2)
            self.assertEqual(server.rejected_connections, 0)
            self.assertTrue(server.already_connected)
            self.assertIs(server.mc_socket, second_socket)

            await second_socket.close()
            await asyncio.wait_for(second_task, timeout=2)
            self.assertFalse(server.already_connected)
            self.assertFalse(server.state["minecraft_connected"])

        asyncio.run(scenario())


if __name__ == "__main__":
    unittest.main(verbosity=2)
