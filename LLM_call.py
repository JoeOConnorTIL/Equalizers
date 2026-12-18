import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from dotenv import find_dotenv, load_dotenv
from google import genai
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)
league_id = 39
season_year = 2023
matchweek = 11


def generate_questions(
    league_id: int,
    season_year: int,
    matchweek: int,
    model: str = "gemini-3.5-flash-lite",
) -> bool:
    try:
        return _generate_questions(league_id, season_year, matchweek, model)
    except Exception:
        logger.exception(
            "Question generation failed for league %s, season %s, matchweek %s using model %s.",
            league_id,
            season_year,
            matchweek,
            model,
        )
        return False


def _generate_questions(
    league_id: int, season_year: int, matchweek: int, model: str
) -> bool:
# 1. Define the strict output schema
    class MathsQuestion(BaseModel):
        question_id: int
        fixture_id: int
        topic: Literal[
            "Addition & Subtraction",
            "Fractions & Percentages",
            "Time",
            "League Table",
        ]
        difficulty: Literal["Core", "Stretch"]
        age_group: Literal["KS1", "KS2"] = Field(
            description="The UK primary age group the question is designed for."
        )
        question_text: str = Field(description="The full word problem for the student.")
        working_out: str = Field(
            description="Step-by-step calculation computed BEFORE the final answer."
        )
        final_answer: str = Field(
            description="The exact, concise answer including units (e.g., 'goals', 'minutes', '%')."
        )


    class MatchweekQuestions(BaseModel):
        league: int
        season: int
        matchweek: int
        generated_at: datetime
        model: str
        questions: list[MathsQuestion]


    class GeneratedQuestions(BaseModel):
        questions: list[MathsQuestion]


    # 2. Load environment variables and initialise client
    load_dotenv(find_dotenv())
    client = genai.Client()  # Reads GEMINI_API_KEY automatically
    # 3. Load matchweek JSON payload

    matchweek_path = (
        Path(__file__).resolve().parent
        / "matchweek_data"
        / f"matchweek_{league_id}_{season_year}_mw{matchweek}.json"
    )

    with matchweek_path.open("r", encoding="utf-8") as json_file:
        payload = json.load(json_file)

    dataset_json = json.dumps(payload, ensure_ascii=False, indent=2)

    # 4. Separate system instructions from the dynamic dataset input
    system_instruction = """
    You are an expert UK primary-school maths teacher and football analyst. Your job is to turn real Premier League match data into engaging, mathematically accurate word problems for KS1 and KS2 pupils.

    ### Age-Group Curriculum Rules
    Generate exactly 5 questions for KS1 and exactly 5 questions for KS2.

    **KS1 (ages 5–7)**
    - Use counting, place value, simple addition and subtraction, comparing quantities, doubling/halving, and simple 24-hour clock or duration questions where appropriate.
    - Keep numbers and calculations accessible. Use mostly one- or two-step problems and avoid fractions, percentages, averages, or complex league-table calculations unless they are very simple.
    - Set `age_group` to `KS1` for every KS1 question.

    **KS2 (ages 7–11)**
    - Use multi-step addition and subtraction, fractions, simple percentages, 24-hour clock calculations, durations, averages, differences, and league-table comparisons where appropriate.
    - Scale the arithmetic appropriately to Year 3–6. Use `Core` for the expected standard and `Stretch` for a more challenging extension.
    - Set `age_group` to `KS2` for every KS2 question.

    ### Mandatory Question Slots
    Complete exactly these 10 slots in this order. Do not replace a slot with a different topic.

    **KS1 slots**
    1. **Goal total:** Use the goals from two teams in one fixture. Add the two values.
    2. **Goal difference:** Use the goals from two teams in a different fixture. Subtract the smaller goal total from the larger total.
    3. **Half of a whole-number team statistic:** Use one team statistic divisible by 2, such as shots, yellow cards, corners, or passes. Halve it.
    4. **First-half versus second-half goals:** Compare the home or away half-time and full-time goal values from one fixture. One question may use addition or subtraction only.
    5. **Card or team count:** Use yellow or red cards for one or two teams in a fixture. Add or compare only the values explicitly present.

    **KS2 slots**
    6. **Shot or pass comparison:** Use one or two team totals for shots or passes. Add or compare them in a one- or two-step calculation.
    7. **Fraction or percentage:** Use shots on target divided by total shots, or possession completing a 100% total. Keep the percentage calculation exact and avoid averaging decimals.
    8. **Player statistic:** Use one player's explicitly listed minutes, passes, tackles, shots, goals, assists, or cards. The question must use no more than two player values.
    9. **Match time:** Use kickoff time, time associated with match events in the payload, 45-minute halves, stoppage time, or half-time duration already present in the payload. Do not add half-time or extra-time assumptions not supported by the fixture data.
    10. **League or match comparison:** Use a win/draw/loss result, goal difference, points already present, or goal totals. Do not invent starting league points or remaining fixtures.

    ### Required Planning and Fact Checks
    Before writing any question, assign each slot:
    - one fixture ID;
    - one or two team or player names;
    - the exact source values that will be used;
    - the arithmetic operation;
    - the expected final answer unit.

    Then, before writing `question_text` for each slot:
    1. Confirm every number appears in the payload or is a standard derivable value such as 45 minutes or a 100% total.
    2. Use no more than two source values in one question.
    3. Use no previous question's answer as an input.
    4. Recalculate the answer in `working_out` and confirm it matches `final_answer`.
    5. Delete the question rather than guessing if a required value is missing or ambiguous.

    ### Good and Bad Examples
    Good KS1 example:
    - Question: "A team scored 4 goals in the first half and 2 goals in the second half. How many goals did they score altogether?"
    - Working: "4 + 2 = 6 goals"
    - This uses simple integers and one explicit operation.

    Good KS2 example:
    - Question: "A team had 14 shots and 5 of them were on target. What fraction were on target?"
    - Working: "5/14"
    - This uses one fraction and source values only.

    Bad pattern:
    - "It was an exciting match full of action. Work out several player statistics, estimate the team's performance, and decide who played best."
    - This is vague and combines unsupported conclusions with too many calculations.

    Do not use invented names, goalscorers, substitutions, attendance, league points, remaining fixtures, or extra-time rules.

    ### Strict Data & Accuracy Constraints
    - **Source of Truth:** Use ONLY the numbers, team names, player names, fixtures, and match events explicitly provided in the JSON payload. Never invent names or statistics.
    - Never add invented baseline values for points, goals, player statistics, cards, shots, possession, or time, even inside hypothetical scenarios. Any number used in the question must come from the payload or be a standard calculation rule clearly derived from it.
    - **Child-Friendly Tone:** Keep language clear, encouraging, and age appropriate. Use British English spelling (e.g., "halftime", "maths", "equaliser").
    - **Step-by-Step Verification:** Always compute `working_out` step-by-step before stating `final_answer`.
    - **No Unsupported Data:** Do not assume attendance, goalscorers, substitutions, or match events are present unless they appear in the payload.
    """

    user_input = f"""
    Generate exactly 10 Premier League maths questions for the following matchweek data:
    - Fill the 10 mandatory slots in the order listed above.
    - Generate exactly 5 questions with `age_group: "KS1"` and exactly 5 with `age_group: "KS2"`.
    - Add `age_group` to every question as a top-level field beside `difficulty`.
    - Return the questions only; the script adds league, season, matchweek, generated_at, and model metadata.
    - Use a different fixture for every slot when possible. A fixture may be repeated only after at least three intervening slots.
    - Keep adjacent questions under different topic slots and use no more than two source values per question.
    - Use straightforward English and one clear football situation; do not use dramatic claims or open-ended performance judgments.
    - Number the questions sequentially from 1 to 10.

    Dataset:
    {dataset_json}
    """

    # 5. Generate and validate structured output, retrying repetitive responses
    def validate_result(candidate: GeneratedQuestions) -> bool:
        ks1_count = sum(question.age_group == "KS1" for question in candidate.questions)
        ks2_count = sum(question.age_group == "KS2" for question in candidate.questions)

        if len(candidate.questions) != 10:
            logger.error(
                "Expected 10 questions, received %s.", len(candidate.questions)
            )
            return False
            
        if ks1_count != 5 or ks2_count != 5:
            logger.error(
                "Expected 5 KS1 and 5 KS2 questions, received %s and %s.",
                ks1_count,
                ks2_count,
            )
            return False

        for question in candidate.questions[:5]:
            if question.age_group != "KS1":
                logger.error("Question positions 1–5 must use age_group KS1.")
                return False
        for question in candidate.questions[5:]:
            if question.age_group != "KS2":
                logger.error("Question positions 6–10 must use age_group KS2.")
                return False

        normalised_text = [
            " ".join(question.question_text.lower().split())
            for question in candidate.questions
        ]
        if len(set(normalised_text)) != len(normalised_text):
            logger.error("The response contains duplicate question text.")
            return False

        expected_ids = list(range(1, 11))
        if [question.question_id for question in candidate.questions] != expected_ids:
            logger.error("Question IDs must be sequential from 1 to 10.")
            return False

        for previous, current in zip(candidate.questions, candidate.questions[1:]):
            if previous.fixture_id == current.fixture_id:
                logger.error(
                    "Adjacent questions repeat fixture %s.", current.fixture_id
                )
                return False
            specialist_topics = {"Fractions & Percentages", "Time", "League Table"}
            if previous.topic in specialist_topics and previous.topic == current.topic:
                logger.error(
                    "Adjacent specialist questions repeat topic '%s'.", current.topic
                )
                return False

        return True


    generated_questions = None
    last_error = None
    for attempt in range(1, 4):
        try:
            interaction = client.interactions.create(
                model=model,
                system_instruction=system_instruction,
                input=user_input,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": GeneratedQuestions.model_json_schema(),
                },
                generation_config={
                    "temperature": 0.3 + (attempt - 1) * 0.02,
                },
            )
            candidate = GeneratedQuestions.model_validate_json(interaction.output_text)
            if validate_result(candidate):
                generated_questions = candidate
                break
            last_error = ValueError("Generated questions failed validation.")
        except Exception as error:
            last_error = error
            logger.warning(
                "Question generation attempt %s/3 failed: %s", attempt, error
            )

    if generated_questions is None:
        logger.error(
            "Gemini could not produce a valid 10-question response after 3 attempts. "
            "Last error: %s",
            last_error,
        )
        return False

    result = MatchweekQuestions(
        league=league_id,
        season=season_year,
        matchweek=matchweek,
        generated_at=datetime.now(timezone.utc),
        model=model,
        questions=generated_questions.questions,
    )

    # 6. Save and print the accepted result
    output_dir = Path(__file__).resolve().parent / "generated"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = (
        output_dir
        / f"questions/league_{league_id}_season_{season_year}_matchweek_{matchweek}_questions.json"
    )
    json_output = result.model_dump_json(indent=2)
    output_file.write_text(json_output, encoding="utf-8")

    logger.info("Saved questions to %s", output_file)
    return True