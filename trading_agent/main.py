import json
import os
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from trading_agent.config import load_config
from trading_agent.graph import build_graph


def write_result_snapshot(
    result: dict,
    output_path: Path,
    run_id: str | None = None,
) -> dict:
    snapshot = {
        **result,
        "schema_version": 1,
        "run_id": run_id or str(uuid4()),
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_name(f".{output_path.name}.{uuid4().hex}.tmp")
    try:
        with temporary_path.open("w", encoding="utf-8") as output_file:
            json.dump(snapshot, output_file, ensure_ascii=False, indent=2, allow_nan=False)
            output_file.write("\n")
        temporary_path.replace(output_path)
    finally:
        temporary_path.unlink(missing_ok=True)
    return snapshot


def main(symbol: str) -> None:
    config = load_config()
    result = build_graph(symbol=symbol, config=config).invoke({})
    default_output_path = Path(__file__).resolve().parents[1] / "results" / "latest.json"
    output_path = Path(os.getenv("TAGENTS_RESULT_FILE", default_output_path))
    snapshot = write_result_snapshot(
        result,
        output_path,
        run_id=os.getenv("TAGENTS_RUN_ID"),
    )
    print(f"Saved structured result: {output_path} (run {snapshot['run_id']})")
    print(result["report"])
    if summary := result.get("llm_summary"):
        print("OLLAMA SUMMARY\n")
        print(summary)


if __name__ == "__main__":
    main("^GDAXI")
