import logging


class JobIdFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if not hasattr(record, "job_id"):
            record.job_id = "-"
        return True


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] job_id=%(job_id)s %(message)s",
    )
    for handler in logging.getLogger().handlers:
        handler.addFilter(JobIdFilter())
