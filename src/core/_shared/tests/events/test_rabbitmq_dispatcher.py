from dataclasses import asdict, dataclass
import json
from unittest.mock import MagicMock, patch

from src.core._shared.events.event import Event
from core._shared.infrastructure.events.rabbitmq_dispatcher import RabbitMQEventDispatcher


@dataclass(frozen=True)
class DummyEvent(Event):
    name: str = "dummy"


class TestRabbitMQEventDispatcher:
    def test_default_queue_name(self):
        dispatcher = RabbitMQEventDispatcher()
        assert dispatcher.queue == "videos.new"

    def test_custom_queue_name(self):
        dispatcher = RabbitMQEventDispatcher(queue="custom.queue")
        assert dispatcher.queue == "custom.queue"

    def test_dispatch_prints_message(self):
        dispatcher = RabbitMQEventDispatcher()
        event = DummyEvent()
        mock_channel = MagicMock()
        mock_connection = MagicMock()
        mock_connection.channel.return_value = mock_channel

        with patch("core._shared.infrastructure.events.rabbitmq_dispatcher.pika.BlockingConnection", return_value=mock_connection):
            with patch("builtins.print") as mock_print:
                dispatcher.dispatch(event)

        mock_channel.queue_declare.assert_called_once_with(queue="videos.new")
        mock_channel.basic_publish.assert_called_once_with(
            exchange="",
            routing_key="videos.new",
            body=json.dumps(asdict(event)),
        )
        mock_print.assert_called_once_with(f"Sent {event} to queue {dispatcher.queue}")
