import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path

from modules.LLM_call import generate_questions
from retrieve_matchweek import retrieve_matchweek

logger = logging.getLogger(__name__)


def _run_dbt_build(selector: str) -> bool:
    project_dir = Path(__file__).resolve().parent / "dbt_project"
    dbt_name = "dbt.exe" if os.name == "nt" else "dbt"
    local_dbt = Path(sys.executable).with_name(dbt_name)
    dbt_executable = str(local_dbt) if local_dbt.is_file() else shutil.which("dbt")

    if dbt_executable is None:
        logger.error("Could not find the dbt executable in the Python environment or PATH.")
        return False

    command = [
        dbt_executable,
        "build",
        "--project-dir",
        str(project_dir),
        "--profiles-dir",
        str(project_dir),
        "--select",
        selector,
    ]

    try:
        result = subprocess.run(
            command,
            cwd=project_dir,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        logger.exception("Could not start dbt build.")
        return False

    if result.stdout.strip():
        logger.info("dbt build output:\n%s", result.stdout.strip())

    if result.returncode != 0:
        logger.error(
            "dbt build failed with exit code %s:\n%s",
            result.returncode,
            result.stderr.strip(),
        )
        return False

    logger.info("dbt build completed successfully.")
    return True


def run_question_generation(league_id: int, season_year: int, matchweek: int) -> bool:
    if not _run_dbt_build("+mart__matchweek"):
        logger.error("Skipping matchweek retrieval and question generation after dbt failure.")
        return False

    matchweek_data_dir = Path(__file__).resolve().parent / "matchweek_data"
    matchweek_data_dir.mkdir(parents=True, exist_ok=True)

    try:
        matchweek_retrieved = retrieve_matchweek(
            league_id=league_id,
            season_year=season_year,
            matchweek=matchweek,
            data_dir=str(matchweek_data_dir),
        )
    except Exception:
        logger.exception("Matchweek retrieval failed; skipping question generation.")
        return False

    if not matchweek_retrieved:
        logger.error("Matchweek retrieval reported failure; skipping question generation.")
        return False

    if not generate_questions(league_id, season_year, matchweek):
        logger.error("Question generation reported failure.")
        return False

    return True


def build_questions_mart() -> bool:
    return _run_dbt_build("+mart__questions")


def remove_matchweek_payload(
    league_id: int,
    season_year: int,
    matchweek: int,
    data_dir: Path | None = None,
) -> bool:
    matchweek_data_dir = data_dir or Path(__file__).resolve().parent / "matchweek_data"
    matchweek_file = (
        matchweek_data_dir
        / f"matchweek_{league_id}_{season_year}_mw{matchweek}.json"
    )

    try:
        matchweek_file.unlink(missing_ok=True)
    except OSError:
        logger.exception("Could not remove matchweek payload file %s", matchweek_file)
        return False

    logger.info("Removed matchweek payload file %s after question upload.", matchweek_file)
    return True
