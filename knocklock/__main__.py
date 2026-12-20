"""Replay synthetic input through the controller without waiting on real time."""

from .engine import KnockController, State


def main() -> None:
    controller = KnockController()
    now = 0.0

    def run_timer() -> None:
        nonlocal now
        deadline = controller.next_deadline
        if deadline is None:
            raise RuntimeError("Expected a pending simulation timer")
        now = deadline
        controller.advance(now)

    def attempt(label: str, *gaps: float) -> None:
        nonlocal now
        now += 1.0
        controller.on_knock(now)
        for gap in gaps:
            now += gap
            controller.on_knock(now)
        run_timer()
        print(f"{now:6.2f}s  {label:<22} {controller.state.value:<12}"
              f"  misses={controller.failed_attempts}")

    print("Virtual time, synthetic knocks")
    attempt("Double speed", 0.1, 0.2, 0.1)
    run_timer()  # End the simulated release window.
    attempt("Long gap moved", 0.4, 0.2, 0.2)
    attempt("One knock missing", 0.2, 0.4)
    attempt("Even spacing", 0.2, 0.2, 0.2)
    if controller.state == State.LOCKED_OUT:
        run_timer()  # Jump straight to the end of the timeout.
    attempt("Retry after timeout", 0.2, 0.4, 0.2)


if __name__ == "__main__":
    main()
