import pandas as pd
import json
import shutil
from typing import Dict, List, Any, Optional
from pathlib import Path


class Storage:
    def __init__(self, data_root: str = None):
        if data_root is None:
            current_file = Path(__file__).resolve()
            data_root = current_file.parent / 'data'

        self.data_root = Path(data_root)
        self.data_root.mkdir(parents=True, exist_ok=True)

    def create_database(self, name: str):
        db_path = self.data_root / name
        if db_path.exists():
            raise ValueError(f"Database '{name}' already exists")

        db_path.mkdir(parents=True, exist_ok=True)

    def drop_database(self, name: str):
        db_path = self.data_root / name
        if not db_path.exists():
            raise ValueError(f"Database '{name}' doesn't exist")

        shutil.rmtree(db_path)

    def database_exists(self, name: str, must_exist: bool = False) -> bool:
        db_path = self.data_root / name
        exists = db_path.exists() and db_path.is_dir()

        if must_exist and not exists:
            raise ValueError(f"Database '{name}' doesn't exist")

        return exists

    def list_databases(self) -> List[str]:
        if not self.data_root.exists():
            return []
        return [d.name for d in self.data_root.iterdir() if d.is_dir()]

    def create_table(self, db_name: str, table_name: str, columns: List[Dict]):
        self.database_exists(db_name, must_exist=True)

        db_path = self.data_root / db_name
        csv_path = db_path / f"{table_name}.csv"
        json_path = db_path / f"{table_name}.json"

        if csv_path.exists():
            raise ValueError(f"Table '{table_name}' already exists in database '{db_name}'")

        metadata = {}
        column_names = []

        for col in columns:
            col_name = col['name']
            col_type = col['type']
            col_modifiers = col.get('modifiers', [])

            metadata[col_name] = [col_type, col_modifiers]
            column_names.append(col_name)

        try:
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
        except Exception:
            import traceback
            traceback.print_exc()
            raise

        try:
            try:
                df = pd.DataFrame(columns=column_names)
                df.to_csv(csv_path, index=False, encoding='utf-8')
            except Exception:
                with open(csv_path, 'w', encoding='utf-8') as f:
                    header = ','.join(column_names) + '\n'
                    f.write(header)
        except Exception:
            import traceback
            traceback.print_exc()
            raise

    def drop_table(self, db_name: str, table_name: str):
        self.table_exists(db_name, table_name, must_exist=True)

        db_path = self.data_root / db_name
        csv_path = db_path / f"{table_name}.csv"
        json_path = db_path / f"{table_name}.json"

        csv_path.unlink()
        if json_path.exists():
            json_path.unlink()

    def table_exists(self, db_name: str, table_name: str, must_exist: bool = False) -> bool:
        csv_path = self.data_root / db_name / f"{table_name}.csv"
        json_path = self.data_root / db_name / f"{table_name}.json"

        exists = csv_path.exists() and json_path.exists()

        if must_exist and not exists:
            raise ValueError(f"Table '{table_name}' doesn't exist in database '{db_name}'")

        return exists

    def list_tables(self, db_name: str) -> List[str]:
        self.database_exists(db_name, must_exist=True)

        db_path = self.data_root / db_name
        tables = [f.stem for f in db_path.glob("*.csv")]
        return tables

    def load_table(self, db_name: str, table_name: str) -> pd.DataFrame:
        self.table_exists(db_name, table_name, must_exist=True)

        csv_path = self.data_root / db_name / f"{table_name}.csv"

        df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)

        if len(df) > 0:
            metadata = self.load_table_metadata(db_name, table_name)
            df = self._convert_dataframe_types(df, metadata)

        return df

    def save_table(self, db_name: str, table_name: str, df: pd.DataFrame):
        self.table_exists(db_name, table_name, must_exist=True)

        csv_path = self.data_root / db_name / f"{table_name}.csv"
        df.to_csv(csv_path, index=False, encoding='utf-8')

    def load_table_metadata(self, db_name: str, table_name: str) -> Dict[str, List]:
        json_path = self.data_root / db_name / f"{table_name}.json"
        if not json_path.exists():
            raise ValueError(f"Metadata for '{table_name}' not founded in '{db_name}'")

        with open(json_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)

        return metadata

    def insert_row(self, db_name: str, table_name: str, values: List[Any]):
        df = self.load_table(db_name, table_name)
        metadata = self.load_table_metadata(db_name, table_name)

        if len(values) != len(metadata):
            raise ValueError(
                f"Column count mismatch: expected {len(metadata)}, got {len(values)}"
            )

        new_row = dict(zip(df.columns, values))
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)

        df = self._convert_dataframe_types(df, metadata)

        self.save_table(db_name, table_name, df)

    def delete_rows(self, db_name: str, table_name: str, condition_func=None) -> int:
        df = self.load_table(db_name, table_name)
        initial_count = len(df)

        if condition_func is None:
            df = pd.DataFrame(columns=df.columns)
        else:
            df = df[~df.apply(condition_func, axis=1)]

        deleted_count = initial_count - len(df)
        self.save_table(db_name, table_name, df)

        return deleted_count

    def _convert_dataframe_types(self, df: pd.DataFrame, metadata: Dict[str, List]) -> pd.DataFrame:
        df = df.copy()

        for col_name, (data_type, modifiers) in metadata.items():
            if col_name not in df.columns or len(df) == 0:
                continue

            try:
                if data_type == 'INTEGER':
                    df[col_name] = df[col_name].replace('', pd.NA)
                    df[col_name] = pd.to_numeric(df[col_name], errors='coerce').astype('Int64')

                elif data_type == 'REAL':
                    df[col_name] = df[col_name].replace('', pd.NA)
                    df[col_name] = pd.to_numeric(df[col_name], errors='coerce').astype(float)

                elif data_type == 'LOGIC':
                    df[col_name] = df[col_name].map({
                        'TRUE': True, 'FALSE': False,
                        'True': True, 'False': False,
                        '1': True, '0': False
                    })

                elif data_type == 'TEXT':
                    df[col_name] = df[col_name].astype(str)

            except Exception:
                pass

        return df