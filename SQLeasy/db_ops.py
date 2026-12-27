# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.

import psycopg2
from psycopg2 import Error
from error_handlers import handle_pg_error


#################################################
####### FreeCodeCamp - tutorial FreeCC.py #######
#################################################

####### connect to the serer and create database #######
def create_server_connection(host_name, user_name, user_pwd, dbName):
  """
  An implemented function prototype, teaching the PostgreSQL ``connect()`` method
  how_to guide. Application <SQLeasy module> use it to check the database server
  connection.

  :paran host_name: host runing the SQL server.
  :paran user_name: user name.
  :paran user_pwd: idem as definition name.
  """
  connection = None
  try:
    connection = psycopg2.connect(
      client_encoding='UTF8',
      host=host_name,
      user=user_name,
      password=user_pwd,
      database=dbName,
      gssencmode='disable'
    )
    connection.autocommit = True
    print("PostgreSQL Database connection successful")
  except Error as err:
    print(handle_pg_error(err, connection=connection, rollback=False))
    connection = None
  
  return connection

####### SECTION create new database #######
def create_database(connection, query):
  '''
  It stablish an initial connection. It should not be used, beyond the initial
  set up of the database connection server. So any new database initial
  configuration(any other database) it will make use of it.

  The actual SQL(Structured Query Language) query, it's saved in a simple
  variable idealy. So you can write SQL commands, as you typed over a
  natural SQL interface.

  :param connection: defined connection. See create_server_connection().
  :param query: python simple string. Save any PostgreSQL valid query to
                modify the defaul value.
  '''
  if connection is None:
    print("Error: No active database connection.")
    return

  cursor = None  
  try:
    cursor = connection.cursor()
    cursor.execute(query)
    print("Database created successfully")
  except Error as err:
    print(handle_pg_error(err, connection=connection, sql=query, rollback=False))
  finally:
    if cursor is not None:
      cursor.close()

####### SECTION modify server connectionfunction #######
def create_db_connection(host_name, user_name, user_pwd, dbName):
  '''
  A function library to reuse the code. It defines a PostgreSQL server connection
  Actualy the only value that not have defults is ``host_name``; not yet
  implemented.

  :param host_name: or machine name.
  :param user_name: a wise choose, to reflect a system agnostic approach(root).
  :param user_pwd: user password.
  :param dbName: user DataBase.
  '''
  connection = None
  try:
      connection = psycopg2.connect(
        client_encoding='UTF8',
        host=host_name,
        user=user_name,
        password=user_pwd,
        database=dbName,
        gssencmode='disable'
      )
      print("PostgreSQL Database connection successful")
  except Error as err:
      print(handle_pg_error(err, connection=connection, rollback=False))
      connection = None

  return connection

####### SECTION define query execution function #######
def execute_query(connection, query, params=None):
  '''
  Function library; method cursor(). As usual, it is passed the connection
  method to the cursor() function libraryin python style, where everything
  is an object; as our connection.
  We wrap the function contents, inside a try ... except sentence, to catch up
  the server answer. Note the commit() method here, because not doing this,
  the actual query will be flushed away, without any effect.

  :param connection: reusable code, as seen before.
  :param query: This argument is a placeholder of the actual SQL function.

  Note that any query that write data(add, delete, modify) to the database, will
  use this execute_query() function. Read(or fetch) data is another way
  to do things, and requires another function by their own.
  '''
  if connection is None:
    raise RuntimeError("No hay conexión activa a la BD.")

  cursor = None
  try:
    cursor = connection.cursor()
    if params is None:
      cursor.execute(query)
    else:
      cursor.execute(query, params)
    connection.commit()
    result = cursor.rowcount
    print("Query successful")
  except Error as err:
    print(handle_pg_error(err, connection=connection, sql=query, rollback=True))
    raise
  finally:
    if cursor is not None:
      cursor.close()

  return result

def execute_atomic_queries(connection, operations):
  """Execute a sequence of SQL operations atomically within a single transaction.

  Each item in `operations` must be a 1-element sequence `(sql,)` or a
  2-element sequence `(sql, params)`. All statements run sequentially on one
  cursor, commit together on success, and trigger a rollback through
  `handle_pg_error` if a database error occurs.
  
  Args:
  connection: Active PostgreSQL database connection.
  operations: Non-empty sequence of `(sql,)` or `(sql, params)` entries.
  
  Returns:
  list[int]: Per-operation `rowcount` values in execution order.
  
  Raises:
  RuntimeError: If `connection` is `None`.
  ValueError: If `operations` is empty or contains a malformed entry.
  Error: Re-raised after rollback and error formatting on database failure.
  """
  if connection is None:
    raise RuntimeError("No hay conexión activa a la BD.")

  if not operations:
    raise ValueError("La secuencia de operaciones no puede estar vacía.")

  rowcounts = []
  cursor = None
  current_sql = None
  current_params = None

  try:
    cursor = connection.cursor()
    for op in operations:
      if isinstance(op, (tuple, list)):
        if len(op) == 2:
          current_sql, current_params = op
        elif len(op) == 1:
          current_sql, current_params = op[0], None
        else:
          raise ValueError(f"Operación inválida en el lote: {op!r}")
      else:
        raise ValueError(f"Operación inválida en el lote: {op!r}")

      if current_params is None:
        cursor.execute(current_sql)
      else:
        cursor.execute(current_sql, current_params)
      rowcounts.append(cursor.rowcount)

    connection.commit()
    print("Atomic transaction successful")
  except Error as err:
    print(
      handle_pg_error(
        err,
        connection=connection,
        sql=current_sql,
        val=current_params,
        rollback=True,
      )
    )
    raise
  finally:
    if cursor is not None:
      cursor.close()

  return rowcounts

## READING DATA
def read_query(connection, query, params=None):
  '''
  Read only function, to interface the database. It differs slightly from
  execute_query() function, with the fetchall() method.

  :param connection: our connection, as usual.
  :param query: those qN* SQL functions, writed as a simple string. I.e:
                "SELECT * FROM clients"
  '''
  if connection is None:
    print("Error: No active database connection.")
    return None

  cursor = None
  result = None
  try:
    cursor = connection.cursor()
    if params is None:
      cursor.execute(query)
    else:
      cursor.execute(query, params)
    result = cursor.fetchall()    
  except Error as err:
    print(handle_pg_error(err, connection=connection, sql=query, rollback=True))
    result = None
  finally:
    if cursor is not None:
      cursor.close()

  return result

def execute_list_query(connection, sql, val):
  """
  PostgreSQL function to push 'packaged' data to the DB. It takes a Python data
  structures -such as a list, and insert directly into the database.
  Useful to store user activity logs or inputs from users into a wiki or
  social media app, we have built.

  If the database is open to other users, it helps to prevent aginsst
  SQL-injection attacks. To acomplish this task it has been used the method
  ``executemany()``.

  It is coincidence the use of the Python placeholder ``%s``. It refers
  to the SQL one, and it does not distiguish betweeen ``str`` or ``int``.
  Using this method it is encouraged to name the ``val`` parameter as
  a specifically named variable, if you think in save the query for automated
  queries; more easy to find inside the config file.

  :parm connection: PostgreSQL connection.
  :parm sql: the SQL command you are trying to run.
  :parm val: a list of Python tuples.
  """
  if connection is None:
    print("Error: No active database connection.")
    return

  cursor = None
  try:
    cursor = connection.cursor()
    cursor.executemany(sql, val)
    connection.commit()
    print("Query successful")
  except Error as err:
    print(handle_pg_error(
      err,
      connection=connection,
      sql=sql,
      val=val, 
      rollback=True))
  finally:
    if cursor is not None:
      cursor.close()
