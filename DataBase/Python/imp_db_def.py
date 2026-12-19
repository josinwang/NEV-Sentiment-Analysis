# Import packages
import duckdb
from pathlib import Path
import pandas as pd


# Default parameters
db_path = Path(__file__).resolve().parent.parent / 'DB' / 'car_comment.db'


# Define function for DB connection
def connect_db (path=None, raise_error=True, console=True):
    # Check given path
    if not path:
        # Fill default DB path
        path = db_path
    # Try
    try:
        # Create DB connection
        connect = duckdb.connect(str(path))
        # Check console
        if console:
            # Print message
            print(f'Connected to DB: {path}')
        # Return
        return connect
        # Error handling
    except Exception as e:
        # Check raise error
        if raise_error:
            # Raise error
            raise RuntimeError(f'DB connection error : {e}') from e
        # Check console
        if console:
            # Print message
            print(f'DB connection error : {e}')
        # Return None
        return None


# Define function for SQL execution
def execute_sql (db_connect, sql, df=None, df_name=None, raise_error=True, console=True):
    # Check DB connection
    if not db_connect:
        # Raise error message
        raise RuntimeError('DB connection is None')
    # Try
    try:
        # Check DF name
        if df_name:
            # Temporary register DF object
            db_connect.register(df_name, df)
        # Execute SQL for db update
        db_connect.execute(sql)
        # Check console
        if console:
            # Print message
            print(f'Executed SQL: {str(sql)}')
        # Return
        return True
        # Error handling
    except Exception as e:
        # Check raise error
        if raise_error:
            # Raise
            raise RuntimeError(f'SQL execution error : {e}') from e
        # Check console
        if console:
            # Print message
            print(f'SQL execution error : {e}')
        # Return False
        return False
    # Finally
    finally:
        # Check DF name
        if df_name:
            # Try
            try:
                # Unregister DF object
                db_connect.unregister(df_name)
            # Except handling
            except Exception:
                # Pass
                pass


# Define function for time to seconds
def convert_to_seconds(time_str):
    # Check string time as None
    if pd.isna(time_str):
        # Return None
        return None
    # Try:
    try:
        # Split parts from time (right to left)
        parts = str(time_str).strip().split(':')
        # Initial total seconds
        total_seconds = 0
        # Loop parts to calculate total seconds
        for i, part in enumerate(parts):
            # Calculate total seconds for h/m/s
            if i == 0: total_seconds += int(part) * 1
            if i == 1: total_seconds += int(part) * 60
            if i == 2: total_seconds += int(part) * 60 * 60
        # Return total seconds
        return total_seconds
    # Except
    except Exception as e:
        # Return None
        return None