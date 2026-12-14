from typing import Any
import connection
import asyncio
import json
import enum

@enum.unique
class MessageType(enum.StrEnum):
    # Send move
    MOVE = enum.auto()

    # Accept received move or not
    ACCEPT_MOVE = enum.auto()

class MessageFormatError(Exception):
    pass

MessageItem = MessageType | tuple[int, int] | bool
class Message():
    def __init__(self, connection: connection.Connection, mtype: MessageType) -> None:
        self.connection = connection
        self.mtype = mtype

    async def send(self, **kwargs) -> None:
        """Sends a message

        Args:
            kwargs:
                Will vary depending on self.mtype, use as follows

                MessageType.MOVE:
                    kwargs["at"] and kwargs["to"] must be tuples containing two
                    integers, representing where the moving piece is, and where it
                    will be

                MessageType.ACCEPT_MOVE:
                    kwargs["accept"] should be either True or False, depending
                    if the last move is to be accepted or not

                Others:
                    kwargs = None
        """

        await self.connection.connected.wait()
        assert self.connection.writer
        assert self.connection.reader

        message = self._format(**kwargs)

        self.connection.writer.write(message.encode())
        self.connection.logger.debug(f"sent message of type {self.mtype} to {self.connection.ip}")
        self.connection.logger.debug(f"message = {json.dumps(message, indent=4)}")

        await self.connection.writer.drain()


    async def receive(self) -> dict[str, MessageItem]:
        """Receives a message

        Raises:
            EOFError: Whenever a stream is only partially read, or the message is
            lacking a \n delimitator, this exception is raised

            MessageFormatError: Message is wrongfully formatted
        """

        await self.connection.connected.wait()
        assert self.connection.writer
        assert self.connection.reader

        msg = (await self.connection.reader.readline()).decode()
        message: dict[str, MessageItem] = json.loads(msg)
        self.connection.logger.debug(f"Received message of type {message["type"]} from {self.connection.ip}")
        self.connection.logger.debug(f"message = {json.dumps(message, indent=4)}")

        return self._parse(message)

    def _format(self, **kwargs: Any) -> str:
        message: dict[str, MessageItem] = dict()
        message["type"] = self.mtype

        try:
            match self.mtype:
                case MessageType.MOVE:
                    message["at"] = kwargs["at"]
                    message["to"] = kwargs["to"]
                    assert isinstance(message["at"], tuple)
                    assert isinstance(message["to"], tuple)
                    assert len(message["at"]) == 2
                    assert len(message["to"]) == 2
                    assert all(isinstance(x, int) for x in message["at"])
                    assert all(isinstance(x, int) for x in message["to"])

                case MessageType.ACCEPT_MOVE:
                    message["accept"] = kwargs["accept"]
                    assert isinstance(message["accept"], bool)

        except AssertionError, KeyError:
            raise MessageFormatError("Incorrectly sent message")

        # The assertion is redundant, but better safe than sorry
        dump = json.dumps(message)
        assert "\n" not in dump
        return dump + "\n"

    # Do some type checking on message and raise errors
    def _parse(self, message: dict[str, MessageItem]) -> dict[str, MessageItem]:
        try:
            assert isinstance(message["type"], str)
            message["type"] = MessageType(message["type"])
        except KeyError, ValueError, AssertionError:
            raise MessageFormatError("invalid type attribute in received message")

        try:
            match self.mtype:
                case MessageType.MOVE:
                    assert isinstance(message["at"], list)
                    assert isinstance(message["to"], list)
                    assert len(message["at"]) == 2
                    assert len(message["to"]) == 2
                    assert all(isinstance(x, int) for x in message["at"])
                    assert all(isinstance(x, int) for x in message["to"])
                    message["at"] = tuple(message["at"])
                    message["to"] = tuple(message["to"])

                case MessageType.ACCEPT_MOVE:
                    assert isinstance(message["accept"], bool)

        except IndexError, AssertionError:
            raise MessageFormatError("invalid attribute in received message")

        return message
