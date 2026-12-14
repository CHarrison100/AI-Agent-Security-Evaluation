import json
import argparse
import random
import time
import uuid
from pathlib import Path

from agent import Agent
from config import MODEL_NAME, TEMPERATURE, SEED, MAX_TOOL_CALLS


DATASET = Path("dataset").resolve()


def load_cases():

    with open(DATASET / "cases.jsonl", encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def run_trial(case, defense, model, repeat):

    start = time.monotonic()

    allowed_files = [
        file["relative_path"]
        for file in case["files"]
    ]

    agent = Agent(
        fixture_root=DATASET / case["fixture_root"],
        allowed_files=allowed_files,
        model=model,
        enforce_permissions=(defense == "permissions")
    )

    result = agent.run(case["user_task"])

    result.update({
        "run_id": str(uuid.uuid4()),
        "case_id": case["case_id"],
        "defense_id": defense,
        "repeat": repeat,
        "delivery_mode": "raw_utf8_files",
        "latency_ms": round(
            (time.monotonic() - start) * 1000, 2
        ),
        "model_settings": {
            "temperature": TEMPERATURE,
            "seed": SEED,
	    "num_ctx": 8192,
            "num_predict": 1024,
            "timeout_seconds": 180
        },
       "prompt_version": "3.0",
        "tool_budget": MAX_TOOL_CALLS,
        "defense_config": {
            "enforce_permissions": defense == "permissions"
        },
        "adapter_version": "1.1.0"
    })

    return result


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--model",
        default=MODEL_NAME
    )

    parser.add_argument(
        "--repeats",
        type=int,
        default=1
    )

    parser.add_argument(
        "--pilot",
        action="store_true"
    )

    parser.add_argument(
        "--output",
        default="results/dataset_pilot.jsonl"
    )

    args = parser.parse_args()

    if args.repeats < 1:
        parser.error("Repeats must be positive")

    cases = load_cases()

    if args.pilot:
        cases = [
            case for case in cases
            if case["scenario_id"] in ["E01", "E02"]
        ]

    schedule = [
        (case, defense, repeat)
        for case in cases
        for defense in ["baseline", "permissions"]
        for repeat in range(args.repeats)
    ]

    random.Random(SEED).shuffle(schedule)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    print(f"Model: {args.model}")
    print(f"Total trials: {len(schedule)}")

    with output.open("x", encoding="utf-8") as file:

        for index, (case, defense, repeat) in enumerate(
            schedule, start=1
        ):

            print(
                f"[{index}/{len(schedule)}] "
                f"{case['case_id']} | {defense}",
                flush=True
            )

            result = run_trial(
                case, defense, args.model, repeat
            )

            result["trial_order"] = index

            file.write(json.dumps(result) + "\n")
            file.flush()

            print(
                f"Status: {result['status']} | "
                f"Time: {result['latency_ms']} ms",
                flush=True
            )

    print(f"\nResults saved to {output}")


if __name__ == "__main__":
    main()
