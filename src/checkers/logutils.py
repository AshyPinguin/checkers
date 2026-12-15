import logging

LOGFILE = None
LOGLEVEL = None
LOG_DISABLED = False

module_logger: logging.Logger | None = None

def init_logger(logfile: str | None = None, loglevel: int | None = None):
    """Initiliazes the LOGLEVEL and LOGFILE variables for logging use. BEFORE USE MAKE SURE THIS IS CALLED"""

    # Python is stupid and this is the proof
    global module_logger
    global LOGFILE
    global LOGLEVEL
    global LOG_DISABLED

    # Be explicit, do you want logging or not?
    assert (logfile and loglevel) or (not logfile and not loglevel)

    if logfile and loglevel and not module_logger:
        module_logger = logging.getLogger(__name__)

        handler = logging.FileHandler(filename=logfile, mode="w")
        handler.setLevel(loglevel)
        handler.setFormatter(logging.Formatter("%(asctime)s: %(message)s"))
        module_logger.addHandler(handler)
        module_logger.setLevel(loglevel)

        LOGFILE = logfile
        LOGLEVEL = loglevel

        module_logger.debug("logger initiliazed!")
    elif not logfile and not loglevel and not module_logger:
        LOG_DISABLED = True
    else:
        assert module_logger
        module_logger.error("init_logger was called atleast twice!")
