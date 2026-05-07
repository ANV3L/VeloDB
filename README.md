# VeloDB - Lightweight SQL Database Implementation

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Pandas](https://img.shields.io/badge/pandas-%23150458.svg)
![Lark](https://img.shields.io/badge/Lark-Parser-green.svg)

A lightweight SQL database implementation in Python, supporting basic database operations with CSV storage and TCP client-server architecture.

## Features

- **SQL Support**: Basic SQL syntax for DDL and DML operations
- **Storage**: Data stored in CSV files with metadata in JSON
- **Network Access**: TCP server for remote database access
- **Multiple Databases**: Create and manage multiple databases
- **Data Types**: Support for INTEGER, REAL, TEXT, and LOGIC types
- **Constraints**: PRIMARY KEY and NOT NULL constraints

## Project Structure

```
├── sql/                  # Core database implementation
│   ├── interpreter/      # SQL parsing and execution
│   │   ├── grammar.lark  # SQL grammar definition
│   │   ├── parser.py     # SQL parser using Lark
│   │   ├── interpreter.py # SQL statement executor
│   │   └── storage.py    # Data storage and retrieval
│   ├── data/             # Storage for database files
│   ├── server.py         # TCP server implementation
│   └── vdb.py            # Direct database interface
└── client/
    └── main.py           # TCP client for connecting to server
```

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/velodb.git
cd velodb
```

2. Install dependencies:
```bash
pip install pandas lark-parser
```

## Usage

### Direct Database Usage

Run VeloDB directly for local SQL execution:

```bash
python sql/vdb.py
```

Example commands:
```sql
CREATE DATABASE shop;
SET DATABASE shop;
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL);
INSERT INTO products VALUES (1, "Laptop", 999.99);
SELECT * FROM products;
```

### Client-Server Mode

1. Start the server:
```bash
python sql/server.py
```

2. Connect with the client:
```bash
python client/main.py
```

3. Enter SQL commands in the client interface.

## Supported SQL Commands

### Data Definition Language (DDL)
- `CREATE DATABASE name;`
- `DROP DATABASE name;`
- `SET DATABASE name;`
- `CREATE TABLE name (col_name data_type [constraints], ...);`
- `DROP TABLE name;`

### Data Manipulation Language (DML)
- `SELECT * FROM table_name;`
- `INSERT INTO table_name VALUES (val1, val2, ...);`
- `DELETE FROM table_name;`

### Data Types
- `INTEGER` - Whole numbers
- `REAL` - Floating point numbers
- `TEXT` - Text strings
- `LOGIC` - Boolean values

### Constraints
- `PRIMARY KEY`
- `NOT NULL`
- `UNIQUE`

## Bicycle Shop Demo

The repository includes a demo bicycle shop database:

```bash
python client/main.py
```

Then choose option 3 to create the bicycle management system:
- Components database with prices
- Bicycles with component relationships
- Cost calculation based on component prices

## Example

```python
from sql.vdb import VDB

# Create VDB instance
vdb = VDB()

# Create and set database
vdb.execute("CREATE DATABASE test;")
vdb.execute("SET DATABASE test;")

# Create table
vdb.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY, 
    name TEXT NOT NULL, 
    age INTEGER
);
""")

# Insert data
vdb.execute("INSERT INTO users VALUES (1, 'John', 25);")
vdb.execute("INSERT INTO users VALUES (2, 'Alice', 30);")

# Query data
result = vdb.execute("SELECT * FROM users;")
print(result)
```

## Technical Details

- SQL parsing using Lark grammar parser
- Data storage in CSV files with Pandas
- Metadata stored in JSON format
- TCP socket-based client-server communication
- In-memory data processing with type conversion

## License

This project is licensed under the MIT License - see the LICENSE file for details.