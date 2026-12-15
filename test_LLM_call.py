# from google import genai
# from dotenv import load_dotenv
# import os
# import json

# data_dir = 'sample_data'
# league_id = 39
# season_year = 2023
# matchweek = 11

# from pathlib import Path

# matchweek_path = (
#     Path(__file__).resolve().parent
#     / "sample_data"
#     / f"matchweek_{league_id}_{season_year}_mw{matchweek}.json"
# )


# load_dotenv()
# GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

# client = genai.Client()

# with matchweek_path.open("r", encoding="utf-8") as json_file:
#     payload = json.load(json_file)

# dataset_json = json.dumps(payload, ensure_ascii=False, indent=2)

# #dataset_json = open(matchweek_path, "r")
# #json = open(matchweek_path, "r")
# #payload = json.loads(json)

# prompt= f""" 

# You are an expert UK Key Stage 2 (Year 5, ages 9–10) primary school maths teacher and football analyst. Your job is to turn real Premier League match data into engaging, mathematically accurate word problems.

# ### Curriculum Rules (UK Year 5 Standard)
# Generate questions covering a balanced mix of these topics:
# 1. **Addition & Subtraction:** Multi-step problems using goals, attendance, or shots (e.g., comparing first-half vs. second-half goals, or total shots across both teams).
# 2. **Fractions & Percentages:** Finding fractions of amounts or simple percentages (e.g., shots on target as a fraction of total shots, or possession splits).
# 3. **Time (24-hour clock & duration):** Calculating match end times from kickoff timestamps, adding 45-minute halves, a 15-minute half-time break, and exact stoppage time minutes.
# 4. **League Table & Comparison:** Calculating points gaps, goal differences, or total points available from remaining games.

# ### Strict Data & Accuracy Constraints
# - **Source of Truth:** Use ONLY the numbers explicitly provided in the JSON payload. Never invent player names, goalscorers, or stats not present in the data.
# - **Child-Friendly Tone:** Keep language clear, encouraging, and accessible for a 9-year-old. Use British English spelling (e.g., "halftime", "maths", "equaliser").
# - **Step-by-Step Verification:** You MUST compute the `working_out` field BEFORE writing the `final_answer` field to guarantee 100% arithmetic accuracy.

# Generate 5 diverse Year 5 maths questions based on the following Premier League match data. Ensure at least one question covers Time (using kickoff and stoppage time) and one covers Fractions or Percentages. Ensure at least one question focuses on an individual player's performance.

# Dataset:
# {dataset_json}
# """
# # Using Interactions

# interaction = client.interactions.create(
#     model="gemini-3.5-flash-lite",
#     input=prompt
# )

# print(interaction.output_text)

import json
import os
from pathlib import Path
from typing import Literal

from dotenv import find_dotenv, load_dotenv
from google import genai
from pydantic import BaseModel, Field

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
    gameweek: str
    questions: list[MathsQuestion]


# 2. Load environment variables and initialise client
load_dotenv(find_dotenv())
client = genai.Client()  # Reads GEMINI_API_KEY automatically

# 3. Load matchweek JSON payload
league_id = 39
season_year = 2023
matchweek = 11

matchweek_path = (
    Path(__file__).resolve().parent
    / "sample_data"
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
9. **Match time:** Use kickoff time, 45-minute halves, stoppage time, or half-time duration already present in the payload. Do not add half-time or extra-time assumptions not supported by the fixture data.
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
- Use a different fixture for every slot when possible. A fixture may be repeated only after at least three intervening slots.
- Keep adjacent questions under different topic slots and use no more than two source values per question.
- Use straightforward English and one clear football situation; do not use dramatic claims or open-ended performance judgments.
- Number the questions sequentially from 1 to 10.

Dataset:
{dataset_json}
"""

# 5. Generate and validate structured output, retrying repetitive responses
def validate_result(candidate: MatchweekQuestions) -> None:
    ks1_count = sum(question.age_group == "KS1" for question in candidate.questions)
    ks2_count = sum(question.age_group == "KS2" for question in candidate.questions)

    if len(candidate.questions) != 10:
        raise ValueError(f"Expected 10 questions, received {len(candidate.questions)}.")
    if ks1_count != 5 or ks2_count != 5:
        raise ValueError(
            f"Expected 5 KS1 and 5 KS2 questions, received {ks1_count} and {ks2_count}."
        )

    for question in candidate.questions[:5]:
        if question.age_group != "KS1":
            raise ValueError("Question positions 1–5 must use age_group KS1.")
    for question in candidate.questions[5:]:
        if question.age_group != "KS2":
            raise ValueError("Question positions 6–10 must use age_group KS2.")

    normalised_text = [
        " ".join(question.question_text.lower().split())
        for question in candidate.questions
    ]
    if len(set(normalised_text)) != len(normalised_text):
        raise ValueError("The response contains duplicate question text.")

    expected_ids = list(range(1, 11))
    if [question.question_id for question in candidate.questions] != expected_ids:
        raise ValueError("Question IDs must be sequential from 1 to 10.")

    for previous, current in zip(candidate.questions, candidate.questions[1:]):
        if previous.fixture_id == current.fixture_id:
            raise ValueError(
                "Adjacent questions repeat the same fixture. "
                "Generate a more varied set."
            )
        specialist_topics = {"Fractions & Percentages", "Time", "League Table"}
        if previous.topic in specialist_topics and previous.topic == current.topic:
            raise ValueError(
                f"Adjacent specialist questions repeat the '{current.topic}' topic. "
                "Generate a more varied set."
            )


result = None
last_error = None
for attempt in range(1, 4):
    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite",
        system_instruction=system_instruction,
        input=user_input,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": MatchweekQuestions.model_json_schema(),
        },
        generation_config={
            "temperature": 0.3 + (attempt - 1) * 0.02,
        },
    )

    try:
        candidate = MatchweekQuestions.model_validate_json(interaction.output_text)
        validate_result(candidate)
        result = candidate
        break
    except Exception as error:
        last_error = error

if result is None:
    raise RuntimeError(
        "Gemini could not produce a varied 10-question response after 3 attempts."
    ) from last_error

# 6. Save and print the accepted result
output_dir = Path(__file__).resolve().parent / "questions"
output_dir.mkdir(parents=True, exist_ok=True)

output_file = (
    output_dir
    / f"league_{league_id}_season_{season_year}_matchweek_{matchweek}_questions.json"
)
json_output = result.model_dump_json(indent=2)
output_file.write_text(json_output, encoding="utf-8")

print(json_output)
print(f"Saved questions to {output_file}")