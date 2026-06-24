import contextvars
import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from domain.messages import BotMessage, UserMessage

_turn_id: contextvars.ContextVar[str] = contextvars.ContextVar("turn_id", default="-")
_sender_id: contextvars.ContextVar[str] = contextvars.ContextVar("sender_id", default="-")

FULL_FORMAT = (
    "%(asctime)s %(levelname)s [turn=%(turn_id)s sender=%(sender_id)s] [%(name)s] %(message)s"
)
COMPACT_FORMAT = "[%(name)s] %(message)s"
BOUNDARY_EXTRA = {"turn_boundary": True}
TURN_SEP = "=" * 80


class TurnAwareFormatter(logging.Formatter):
    def __init__(self) -> None:
        super().__init__()
        self._full = logging.Formatter(FULL_FORMAT)
        self._compact = logging.Formatter(COMPACT_FORMAT)

    def format(self, record: logging.LogRecord) -> str:
        if record.msg == "" and not record.args:
            return ""
        if getattr(record, "turn_boundary", False):
            return self._full.format(record)
        return self._compact.format(record)


class TurnContextFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.turn_id = _turn_id.get()
        record.sender_id = _sender_id.get()
        return True


def bind_turn_context(*, turn_id: str, sender_id: str) -> None:
    _turn_id.set(turn_id)
    _sender_id.set(sender_id)


def clear_turn_context() -> None:
    _turn_id.set("-")
    _sender_id.set("-")


def _format_user_input(user_message: UserMessage) -> str:
    if user_message.type.value == "text":
        return user_message.text or ""
    if user_message.object is not None:
        return f"object:{user_message.object.type}:{user_message.object.id}"
    return ""


def log_turn_start(
    logger: logging.Logger,
    *,
    turn_id: str,
    sender_id: str,
    user_message: UserMessage,
) -> None:
    logger.info(TURN_SEP, extra=BOUNDARY_EXTRA)
    logger.info(
        "[turn start] turn_id=%s sender_id=%s type=%s input=%r",
        turn_id,
        sender_id,
        user_message.type.value,
        _format_user_input(user_message),
        extra=BOUNDARY_EXTRA,
    )


def log_turn_end(
    logger: logging.Logger,
    *,
    turn_id: str,
    bot_messages: list[BotMessage],
) -> None:
    texts = [msg.text for msg in bot_messages if msg.text]
    logger.info(
        "[turn end] turn_id=%s bot_count=%d texts=%s",
        turn_id,
        len(bot_messages),
        texts,
        extra=BOUNDARY_EXTRA,
    )
    logger.info("-" * 80, extra=BOUNDARY_EXTRA)
    logger.info("")
    logger.info("")
    logger.info("")


def setup_logging(level: str = "INFO", log_dir: str = "logs") -> None:
    root = logging.getLogger()
    if root.handlers:
        return

    log_path = Path(__file__).parents[1] / log_dir
    log_path.mkdir(parents=True, exist_ok=True)

    log_level = getattr(logging, level.upper(), logging.INFO)
    root.setLevel(log_level)

    formatter = TurnAwareFormatter()
    turn_filter = TurnContextFilter()

    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(formatter)
    console.addFilter(turn_filter)
    root.addHandler(console)

    file_handler = RotatingFileHandler(
        log_path / "app.log",
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    file_handler.addFilter(turn_filter)
    root.addHandler(file_handler)
