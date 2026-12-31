
import csv
import sys

from functools import wraps
from typing import Callable, ParamSpec


P = ParamSpec("P")


def handle_errors(
    func: Callable[P, int]
) -> Callable[P, int]:

    @wraps(func)
    def wrapper(
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> int:
        try:
            return func(*args, **kwargs)

        except ValueError as error:
            print(f"ERROR: {error}", file=sys.stderr)
            print(
                "HINT: Check your input and try again.",
                file=sys.stderr,
            )
            return 1

        except (OSError, csv.Error) as error:
            print(f"FILE ERROR: {error}", file=sys.stderr)
            print(
                "HINT: Check the file path and permissions.",
                file=sys.stderr,
            )
            return 1

        except (KeyboardInterrupt, EOFError):
            print(
                "\nOperation cancelled.",
                file=sys.stderr,
            )
            return 1

    return wrapper
