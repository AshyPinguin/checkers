from ipaddress import ip_address, IPv4Address, IPv6Address
import asyncio
import logging

IP = IPv4Address | IPv6Address


class Connection():
    PORT = 1024

    # TODO: allow caller to set logging level and logging file
    def __init__(self, ip: str, local: str, logfile: str | None = None, loglevel: int | None = None, hosting: bool = False) -> None:
        """Creates a Connection object
        After calling init, it is necessary to await .config() and .connected.wait()
        before trying to use the object

        Args:
            ip:      IP of the other player to connect to, both IPv4 and IPv6 are fine
            local:   Local IP, mostly used to play on localhost via 127.0.0.1/127.0.0.2
            hosting: If set to True, this player will wait for the connections first
        """
        self.writer: asyncio.StreamWriter | None = None
        self.reader: asyncio.StreamReader | None = None
        self.connected = asyncio.Event()
        self.hosting = hosting
        self.local = local
        self.ip = ip

        # Be explicit, do you want logging or not?
        assert (logfile and loglevel) or (not logfile and not loglevel)

        self.logger = logging.getLogger("connection")
        if logfile and loglevel:
            handler = logging.FileHandler(filename=logfile, mode="w")
            handler.setLevel(loglevel)
            handler.setFormatter(logging.Formatter("%(asctime)s: %(message)s"))
            self.logger.addHandler(handler)
            self.logger.setLevel(loglevel)
        else:
            self.logger.disabled = True

    # This separation is needed because __init__ must return an object, not a coroutine,
    # and therefore cannot be async
    async def config(self) -> None:
        """Configures Connection object
        This will, eventually, call self.connected.set()
        """
        if self.hosting:
            await asyncio.start_server(
                client_connected_cb = self._check_connection,
                start_serving = True,
                keep_alive = True,
                host = self.local,
                port = self.PORT,
            )

        else:
            timeout = 20
            while not self.connected.is_set():
                try:
                    self.reader, self.writer = await asyncio.open_connection(
                        local_addr = (self.local, 0),
                        port = self.PORT,
                        host = self.ip,
                    )

                    self.connected.set()
                except ConnectionRefusedError as E:
                    if timeout <= 0:
                        raise ConnectionRefusedError("Timeout ended") from E

                    await asyncio.sleep(1)
                    timeout -= 1
                else:
                    self.connected.set()

    # Checks if an opened connection matches self.ip
    async def _check_connection(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        ip, _ = writer.get_extra_info("peername")
        self.logger.debug(f"checking connection from {ip}")

        if ip_address(ip) != ip_address(self.ip) or self.connected.is_set():
            self.logger.debug(f"Connection refused: {ip}")
            writer.close()
            await writer.wait_closed()
        else:
            self.logger.debug(f"Connection accepted: {ip}")
            self.writer = writer
            self.reader = reader
            self.connected.set()
