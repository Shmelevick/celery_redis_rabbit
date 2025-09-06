import logging

from config import (
    get_connection,
    configure_logging,
)

log = logging.getLogger(__name__)


def main():
    configure_logging()
    with get_connection() as connection:
        log.info("Created connection: %s", connection)
        with connection.channel() as channel:
            log.info("Created channel: %s", channel)
            while True:
                pass


if __name__ == "__main__":
    main()
