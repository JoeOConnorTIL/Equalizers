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
You are an expert UK Key Stage 2 (Year 5, ages 9–10) primary school maths teacher and football analyst. Your job is to turn real Premier League match data into engaging, mathematically accurate word problems.

### Curriculum Rules (UK Year 5 Standard)
Generate questions covering a balanced mix of these topics:
1. **Addition & Subtraction:** Multi-step problems using goals, attendance, or shots (e.g., comparing first-half vs. second-half goals, or total shots across both teams).
2. **Fractions & Percentages:** Finding fractions of amounts or simple percentages (e.g., shots on target as a fraction of total shots, or possession splits).
3. **Time (24-hour clock & duration):** Calculating match end times from kickoff timestamps, adding 45-minute halves, a 15-minute half-time break, and exact stoppage time minutes.
4. **League Table & Comparison:** Calculating points gaps, goal differences, or total points available from remaining games.

### Strict Data & Accuracy Constraints
- **Source of Truth:** Use ONLY the numbers explicitly provided in the JSON payload. Never invent player names, goalscorers, or stats not present in the data.
- **Child-Friendly Tone:** Keep language clear, encouraging, and accessible for a 9-year-old. Use British English spelling (e.g., "halftime", "maths", "equaliser").
- **Step-by-Step Verification:** Always compute `working_out` step-by-step before stating `final_answer`.
"""

user_input = f"""
Generate 5 diverse Year 5 maths questions based on the following Premier League match data.
- Ensure at least one question covers Time (using kickoff and stoppage time).
- Ensure at least one question covers Fractions or Percentages.
- Ensure at least one question focuses on an individual player's performance (if player data is present in the dataset).

Dataset:
{dataset_json}
"""

# 5. Call the Interactions API with structured outputs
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
        "temperature": 0.2,
    },
)

# 6. Validate and parse into a Pydantic object
result = MatchweekQuestions.model_validate_json(interaction.output_text)

# Print nicely formatted JSON
print(result.model_dump_json(indent=2))