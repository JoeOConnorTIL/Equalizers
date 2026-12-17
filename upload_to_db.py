import duckdb
from dotenv import load_dotenv
import os
from pathlib import Path
from logging import getLogger

logger =getLogger()
load_dotenv()
motherduck_token= os.getenv('DBT_ENV_SECRET_MOTHERDUCK_TOKEN')

def upload_to_db(
    target_dir: str = "./data", database: str = "my_db", schema: str = "development"
) -> bool:
    base_path = Path(target_dir)
    if not base_path.is_dir():
        logger.error("Upload directory does not exist: %s", base_path)
        return False

    con = None
    all_succeeded = True
    try:
        con = duckdb.connect(f'md:?motherduck_token={motherduck_token}')

        for folder in base_path.iterdir():
            if not folder.is_dir():
                continue

            files = [file_path for file_path in folder.rglob("*.json") if file_path.is_file()]
            if not files:
                continue

            raw_table = f"{folder.name}_raw"
            table_name = f"{database}.{schema}.{raw_table}"
            table_exists = bool(
                con.sql(f"""
                    SELECT 1
                    FROM information_schema.tables
                    WHERE table_catalog = '{database}'
                      AND table_schema = '{schema}'
                      AND table_name = '{raw_table}'
                """).fetchone()
            )

            if table_exists:
                files_to_insert = files
            else:
                first_file = files[0]
                try:
                    con.execute(f"""
                        CREATE TABLE {table_name} AS
                        SELECT * FROM '{first_file.as_posix()}'
                    """)
                    first_file.unlink()
                    logger.info("Created table %s from %s", table_name, first_file)
                except Exception:
                    logger.exception("Could not create table %s from %s", table_name, first_file)
                    all_succeeded = False
                    continue
                files_to_insert = files[1:]

            for file_path in files_to_insert:
                try:
                    con.execute(f"""
                        INSERT INTO {table_name}
                        BY NAME
                        SELECT * FROM '{file_path.as_posix()}'
                    """)
                    file_path.unlink()
                    logger.info("Loaded %s to %s", file_path, table_name)
                except Exception:
                    logger.exception("Could not load %s to %s", file_path, table_name)
                    all_succeeded = False

        return all_succeeded
    except Exception:
        logger.exception("Database upload failed for directory %s", base_path)
        return False
    finally:
        if con is not None:
            con.close()
