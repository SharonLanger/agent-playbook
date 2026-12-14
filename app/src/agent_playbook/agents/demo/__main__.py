"""Run the standalone agent with two scripted virtual reads."""

import argparse
import asyncio
import sys

from agent_playbook.agents.demo import DemoAgent
from agent_playbook.execution.adapters.fake import FakeAction, FakeAdapter
from agent_playbook.execution.harness import Harness
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionStatus


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--delay",
        type=float,
        default=0.0,
        metavar="SECONDS",
        help="pause after each tool call before displaying its result (default: 0)",
    )
    parser.add_argument(
        "--disconnect", action="store_true", help="disconnect after the first result"
    )
    args = parser.parse_args(argv)

    actions = (
        FakeAction("read_file", input={"path": "docs/intro.md"}),
        FakeAction("read_file", input={"path": "docs/setup.md"}),
    )
    try:
        adapter = FakeAdapter(
            actions=actions,
            disconnect_after=1 if args.disconnect else None,
            delay_seconds=args.delay,
        )
    except ValueError:
        parser.error("--delay must be a finite, nonnegative number of seconds")

    agent = DemoAgent(Harness(adapter), output=sys.stdout)
    request = ExecutionRequest(task="Read docs/intro.md and docs/setup.md.")
    try:
        result = asyncio.run(agent.run(request))
    except ConnectionError as error:
        print(f"DemoAgent failed: {error}", file=sys.stderr, flush=True)
        return 1
    return 0 if result.status is ExecutionStatus.COMPLETED else 1


if __name__ == "__main__":
    sys.exit(main())
