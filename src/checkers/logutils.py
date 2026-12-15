import logging

LOGFILE = None
LOGLEVEL = None
LOG_DISABLED = False
LOG_HANDLER = None

module_logger = None

def logging_init(logfile: str | None = None, loglevel: int | None = None) -> None:
    """Initiliazes the LOGLEVEL and LOGFILE variables for logging use. BEFORE USE MAKE SURE THIS IS CALLED"""

    # Python is stupid and this is the proof
    global module_logger
    global LOGFILE
    global LOGLEVEL
    global LOG_DISABLED
    global LOG_HANDLER

    # Be explicit, do you want logging or not?
    assert (logfile and loglevel) or (not logfile and not loglevel)

    if not module_logger:
        assert not (LOG_HANDLER and LOGLEVEL and LOGFILE)

        module_logger = logging.getLogger(__name__)

        LOG_HANDLER = logging.FileHandler(filename=logfile, mode="w")
        LOG_HANDLER.setLevel(loglevel)
        LOG_HANDLER.setFormatter(logging.Formatter("%(asctime)s: %(message)s"))
        module_logger.addHandler(LOG_HANDLER)
        module_logger.setLevel(loglevel)

        LOGFILE = logfile
        LOGLEVEL = loglevel

        module_logger.debug("logger initiliazed!")
    else:
        assert module_logger
        module_logger.error("init_logger was called atleast twice!")

    if not logfile and not loglevel and not module_logger:
        LOG_DISABLED = True

def new_logger(name: str) -> logging.Logger:
    """Make a new logger with name (prefer to use __name__)"""

    assert LOG_HANDLER and LOGFILE and LOGLEVEL
    logger = logging.getLogger(name)
    logger.addHandler(LOG_HANDLER)
    logger.setLevel(LOGLEVEL)
    logger.disabled = LOG_DISABLED
    return logger
