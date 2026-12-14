from ipaddress import ip_address, IPv4Address, IPv6Address
import asyncio
import logging

IP = IPv4Address | IPv6Address


class Connection():
    PORT = 1024

    # TODO: allow caller to set logging level and logging file
    def __init__(self, ip: str, local: str, hosting: bool = False) -> None:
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

        self.logger = logging.getLogger(__name__)
        self.handler = logging.StreamHandler()
        self.logger.setLevel(logging.DEBUG)
        self.handler.setLevel(logging.DEBUG)
        self.logger.addHandler(self.handler)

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
            self.reader, self.writer = await asyncio.open_connection(
                local_addr = (self.local, 0),
                port = self.PORT,
                host = self.ip,
            )

            self.connected.set()

    # Checks if an opened connection matches self.ip
    async def _check_connection(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        ip, _ = writer.get_extra_info("peername")
        self.logger.debug(f"In check connection: {ip}")

        if ip_address(ip) != ip_address(self.ip) or self.connected.is_set():
            self.logger.debug(f"Connection refused: {ip}")
            writer.close()
            await writer.wait_closed()
        else:
            self.logger.debug(f"Connection accepted: {ip}")
            self.writer = writer
            self.reader = reader
            self.connected.set()

    def print_info(self) -> None:
        assert self.connected.is_set()
        self.logger.debug(f"Connected to {self.ip}; Hosting = {self.hosting}")



# Just for testing
async def main() -> None:
    logging.getLogger("asyncio").setLevel(logging.DEBUG)

    ip = input("ip: ")
    local = input("local: ")
    hosting = input("hosting [y/n]: ").strip().lower() == "y"

    conn: Connection = Connection(ip, local, hosting=hosting)
    await conn.config()
    await conn.connected.wait()

    conn.print_info()

if __name__ == "__main__":
    asyncio.run(main())
