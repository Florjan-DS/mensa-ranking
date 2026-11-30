import os

import psycopg
from psycopg.rows import dict_row


def connect():
    # One connection per request; rows come back as dicts.
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)