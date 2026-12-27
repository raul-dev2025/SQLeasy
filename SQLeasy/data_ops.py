# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.
import os
import pandas as pd
import knownQueries as sql_strings
import db_session, display_initiator, db_ops


def _resolve_query(user_query=None):
  """
  Descripción corta de la función.
  """
  if user_query is None:
    from cli_app import select_query_from_library
    user_query = select_query_from_library()

  if user_query is None:
    print("Consulta cancelada.")
    return

  return user_query

def createTable(user_query=None):
  """
  This method creates a table. As usual wrap the query fn() inside
  a python function-documentation block.

  :param user_query: dimamically initialized value.
  """
  user_query = _resolve_query(user_query)

  if user_query is None:
    return

  db_session.run_with_connection(FreeCC.execute_query, user_query)

def deleteTable(user_query=None):
  """
  This method deletes a table. As usual wrap the query fn() inside
  a python function-documentation block.

  :param user_query: dimamically initialized value.
  """
  user_query = _resolve_query(user_query)

  if user_query is None:
    return

  db_session.run_with_connection(FreeCC.execute_query, user_query)

def start_query(user_query=None):
  """
  Starts a new query on the server side.

  :param user_query: dimamically initialized value.
  """
  from export_ops import register_query_results
  user_query = _resolve_query(user_query)

  if db_session.active_connection is None:
    print(sql_strings.fail_con)
    return
  
  results = FreeCC.read_query(db_session.active_connection, user_query)
  
  if results is None:
    return
  
  for result in results:
    print(result)

  register_query_results(user_query, results)
  return results

def insert_into_table(user_query=None):
  """
  Insert into table <table name>. It takes no arguments;
  just remember to not overlap the index on automatic fields
  where the table definition field is configured as an
  'AUTO_INCREMENT' value.
  Push the row value for the 'AUTO_INCREMENT' field as NULL;
  otherwise the table will end up with an index field -usually,
  overlapping identifiers.

  The query saved as python string, is the main entry point.
  Use that to adjust the task.
  """
  user_query = _resolve_query(user_query)

  if user_query is None:
    return

  db_session.run_with_connection(FreeCC.execute_query, user_query)

def delete_from_table(user_query=None):
  """
  Deletes records from a table. As usual wrap the query fn()
  inside a python function-documentation block.

  :param user_query: dimamically initialized value.
  """
  user_query = _resolve_query(user_query)

  if user_query is None:
    return

  db_session.run_with_connection(FreeCC.execute_query, user_query)

def modify_table(user_query=None):
  """
  A function wrapper. It calls execute_query() wich takes two arguments.
  In fact, you can use this method to execute any query. As usual wrap the
  query fn() inside a python function-documentation block.

  :param user_query: dimamically initialized value.
  """
  user_query = _resolve_query(user_query)

  if user_query is None:
    return

  db_session.run_with_connection(FreeCC.execute_query, user_query)

def modify_many_table(user_query=None):
  """
  A function wrapper. It calls execute_list_query().
  The function takes an extra argument; ``val``. It is a Python's object
  structure, a list of tuples. As usual wrap the query fn() inside a python
  function-documentation block and left the object untouched.

  :param user_query: dimamically initialized value.
  """
  user_query = _resolve_query(user_query)

  if user_query is None:
    return

  print(f"Serán insertados los datos de la consulta: {user_query}")
  db_session.run_with_connection(FreeCC.execute_list_query,
            user_query, sql_strings.val)

def dump_html(user_query=None, p_list=None):
  '''
  Specific to the Pandas library. Default's Pandas method requires a list of
  lists, as starting point to build the data frame(our database query). So
  we need to transform a list of tuples(the actual output), to a more
  convenient way, to work with the returned datum. It takes no arguments.
  This implementation is a "all-or-nothing" method, that writes the table
  directly into a "dump.html" file.
  '''
  user_query = _resolve_query(user_query)

  if user_query is None:
    return

  if db_session.active_connection is None:
    print(sql_strings.fail_con)
    return

  results = FreeCC.read_query(db_session.active_connection, user_query)
  a_list = []
  for result in results:
    result = list(result)
    a_list.append(result)

  df = pd.DataFrame(a_list, columns=p_list)
  print(df)

  with open('dump.html', mode="w", encoding="utf-8") as a_file:
    html = df.to_html(index=False)
    a_file.write(html)

  display_initiator.dump_html_styled('dump.html')

def prepare_mailing_tuples(user_query=None):
  """
  Llama a start_query para obtener los registros, da formato de tuplas 
  a los resultados y los guarda directamente en el archivo pymes.py 
  dentro de la carpeta Tuplas.
  """
  from io_ops import persist_tuples
  
  filepath = "SQLeasy/Tuplas/out.py"
  user_query = _resolve_query(user_query)
  results = start_query(user_query)

  if not results:
    print("No se encontraron registros.")
    return
  
  cleaned_tuples = []
  for row in results:
    name, email = row[1], row[6]

    if email is not None:
      cleaned_tuples.append((name, email))

  persist_tuples(cleaned_tuples, filepath)
