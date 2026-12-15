from checkers.ui.app import Checkers
import checkers.logutils as logutils
import logging

def main():
    logutils.logging_init("meow.log", logging.DEBUG)

    app = Checkers()
    app.run()

if __name__ == "__main__":
    main()
