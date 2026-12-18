import duckdb
from dotenv import load_dotenv
import os
import logging

load_dotenv()
motherduck_token= os.getenv('DBT_ENV_SECRET_MOTHERDUCK_TOKEN')
database='my_db'
schema='development'
endpoint='fixtures'
table_name='fixtures'
logger=logging.getLogger()

def game_ids_already_loaded(schema='development', endpoint='fixtures') -> list[int] | None:

    """
    Returns a list of the game id's already loaded into the raw table within your schema. The naming convention for the raw tables is endpoint_raw. This function defaults to the 'fixtures' endpoint and the 'development' schema and therefore the fixtures_raw table within development. This function also requires that you define a valid motherduck_token before calling the function.
    """

    con = None
    try:
        con = duckdb.connect(f'md:?motherduck_token={motherduck_token}')

        if endpoint == 'fixtures':
            fixture_ids= (
                con.execute(f"""select unnest(response)['fixture']['id'] as id from {schema}.{endpoint}_raw""")
                .df()['id']
                .tolist()
            )
        elif endpoint == 'statistics':
            fixture_ids= (
                con.execute(f"""select CAST(parameters['fixture'] AS INTEGER) as id from {schema}.{endpoint}_raw""")
                .df()['id']
                .tolist()
            )
        else:
            logger.error("Unsupported endpoint for loaded fixture IDs: %s", endpoint)
            return None

        logger.info(f'Existing {endpoint} list fetched')
        return fixture_ids
    
    except Exception:
        logger.exception("Could not retrieve loaded IDs for endpoint %s", endpoint)
        return None
    finally:
        if con is not None:
            con.close()
