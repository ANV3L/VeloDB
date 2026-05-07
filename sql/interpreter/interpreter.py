import pandas as pd
from typing import Any, List, Dict
from interpreter.parser import (
    Statement, CreateDatabaseStatement, DropDatabaseStatement,
    CreateTableStatement, InsertStatement, SelectStatement,
    SetDatabaseStatement, DropTableStatement, DeleteStatement
)
from interpreter.storage import Storage


class SQLInterpreter:
    def __init__(self, data_root: str):
        self.storage = Storage(data_root)
        self.current_database = None

    def execute(self, statement: Statement) -> str:
        try:
            if isinstance(statement, CreateDatabaseStatement):
                self.storage.create_database(statement.name)
                return f"Database '{statement.name}' is created"

            elif isinstance(statement, SetDatabaseStatement):
                self.storage.database_exists(statement.name, must_exist=True)
                self.current_database = statement.name
                return f"Active database set: {statement.name}"

            elif isinstance(statement, DropDatabaseStatement):
                self.storage.drop_database(statement.name)
                if self.current_database == statement.name:
                    self.current_database = None
                return f"Database '{statement.name}' dropped"

            elif isinstance(statement, CreateTableStatement):
                self._require_database()
                cols = [
                    {
                        'name': c.name,
                        'type': c.data_type,
                        'modifiers': c.modifiers
                    }
                    for c in statement.columns
                ]
                self.storage.create_table(self.current_database, statement.name, cols)
                return f"Table '{statement.name}' created in '{self.current_database}'"

            elif isinstance(statement, DropTableStatement):
                self._require_database()
                self.storage.drop_table(self.current_database, statement.name)
                return f"Table '{statement.name}' dropped from '{self.current_database}'"

            elif isinstance(statement, InsertStatement):
                self._require_database()
                values = [self._evaluate_expression(val) for val in statement.values]
                self.storage.insert_row(self.current_database, statement.table, values)
                return "Row inserted"

            elif isinstance(statement, SelectStatement):
                self._require_database()
                df = self.storage.load_table(self.current_database, statement.from_clause)

                if statement.projection == '*':
                    result_df = df
                else:
                    result_df = df

                return self._dataframe_to_string(result_df)

            elif isinstance(statement, DeleteStatement):
                self._require_database()
                count = self.storage.delete_rows(self.current_database, statement.table, None)
                return f"{count} rows deleted"

            else:
                return f"ERROR Unsupported statement type: {type(statement).__name__}"

        except ValueError as e:
            return f"ERROR {str(e)}"
        except Exception as e:
            import traceback
            traceback.print_exc()
            return f"ERROR {str(e)}"

    def _require_database(self):
        if not self.current_database:
            raise ValueError("No database selected")

    def _evaluate_expression(self, expr):
        if isinstance(expr, (int, float, str, bool, type(None))):
            return expr

        if hasattr(expr, 'value'):
            return expr.value

        return expr

    def _dataframe_to_string(self, df: pd.DataFrame) -> str:
        if df.empty:
            return "Empty set"
        return df.to_string(index=False)