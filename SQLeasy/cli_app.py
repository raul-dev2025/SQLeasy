# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.
import os, importlib
import knownQueries as sql_strings, client_onboarding as singup
import db_session, io_ops, data_ops, display_initiator
import export_ops, data_filters, client_offboarding


def prompt_user():
  """
  Just another of those informational and tedious user prompts. Future
  implemetations of this function, could change their actual functionallity.

  :param return: name; user data.
  """
  name = input('>>> ')
  if not isinstance(name, str):
     print('Invalid entry...')

  return name

def clear_screen():
  """
  Clear the screen before executing the selected option.
  """
  os.system('cls' if os.name == 'nt' else 'clear')

# TODO: revisar desajuste de firma frente a client_offboarding / run_client_offboarding().
def launch_client_onboarding():
  onboarding_filepath = filepath = "SQLeasy/Tuplas/pymes.py"
  db_conn = db_session.active_connection
  return run_client_onboarding(onboarding_filepath, db_conn)

def run_client_onboarding(filepath, db_conn=None):
  """
  Run the interactive client onboarding workflow by
  generating the template, opening the editor, safely
  reading the dictionary, and registering the client.
  """
  print(f"Preparando plantilla de alta en {filepath}")
  io_ops.write_onboarding_template(filepath)

  while True:
    print(f"Abriendo {filepath} en el editor...")
    rc = io_ops.open_in_editor(filepath)
    if rc != 0:
      print(f"El editor finalizó con código {rc}. Alta cancelada.")
      return False

    try:
      raw_data = io_ops.read_onboarding_dict(filepath)
      parsed = singup.parse_onboarding_input(raw_data)
      normalized = singup.normalize_onboarding_data(parsed)
      return singup.register_client_onboarding(db_conn, normalized)
    except (SyntaxError, ValueError, TypeError) as exc:
      print(f"Error en los datos del archivo: {exc}")
      retry = (
        input("¿Desea volver a editar el archivo? [s/N]: ").strip().lower()
      )
      if retry != "s":
        print("Alta cancelada.")
        return False





def _reload_query_module(module):
  """
  Reload a query module using importlib.reload, logging import
  or syntax errors and returning the original module as a fallback.
  """
  try:
    loaded = importlib.reload(module)
    return loaded

  except (SyntaxError, ValueError, TypeError, ImportError) as exc:
    print(f"Error {exc}")
    return module

def _resolve_query_library():
  """
  Prompt the user to select a query library or alias, reload the resolved module, and return (lib_name, module) or None if cancelled.
  """
  prev_lib = sql_strings.mem_st.get("library")

  while True:
    lib_prompt = f"Librería [{prev_lib}] (o 'q' para cancelar): " if prev_lib else "Librería (o 'q' para cancelar): "
    lib_input = input(lib_prompt).strip()

    if lib_input.lower() in ("q", "cancel"):
      return None

    lib_name = lib_input or prev_lib
    if not lib_name:
      print("Debe indicar el nombre de la librería o su alias.")
      continue

    module = getattr(sql_strings, lib_name, None)
    if module is None:
      try:
        module = importlib.import_module(f"Queries.postgres.{lib_name}")
      except ModuleNotFoundError:
        print(f"No se encontró la librería '{lib_name}' en knownQueries ni en Queries.")
        continue

    module = _reload_query_module(module)

    return (lib_name, module)

def _resolve_query_attribute(module, lib_name, prev_query=None):
  """
  Prompt the user for a query attribute name within the 
  resolved module, reusing the previous selection when 
  available, and return (query_name, query_value) or 
  None if cancelled.
  """
  prev_query = prev_query or sql_strings.mem_st.get("query")

  while True:
    query_prompt = f"Consulta [{prev_query}] (o 'q' para cancelar): " if prev_query else "Consulta (o 'q' para cancelar): "
    query_input = input(query_prompt).strip()

    if query_input.lower() in ("q", "cancel"):
      return None

    query_name = query_input or prev_query
    if not query_name:
      print("Debes indicar el nombre de la variable de consulta.")
      continue

    query_value = getattr(module, query_name, None)
    if query_value is None:
      print(f"No existe la consulta '{query_name}' en '{lib_name}'.")
      continue

    return query_name, query_value

def _resolve_table_placeholder(context):
  """
  Resolve the {table_name} placeholder in context["query_value"],
  reusing any previous table selection, and return (resolved_query,
  table_name) or None if cancelled.
  """
  # TODO: validación avanzada

  query_value = context.get("query_value")
  prev_table = context.get("prev_table") or sql_strings.mem_st.get("table")

  if not isinstance(query_value, str) or "{table_name}" not in query_value:
    return (query_value, None)

  while True:
    table_prompt = f"Tabla [{prev_table}] (o 'q' para cancelar): " if prev_table else "Tabla (o 'q' para cancelar): "
    table_input = input(table_prompt).strip()

    if table_input.lower() in ("q", "cancel"):
      return None

    table_name = table_input or prev_table
    if not table_name:
      print("Debe indicar el nombre de la tabla.")
      continue

    resolved_query = query_value.replace("{table_name}", table_name)
    return (resolved_query, table_name)

def _persist_query_selection(context):
  """
  Persist the selected library, query name, optional table
  name, and optional target attribute on knownQueries using
  the provided context dictionary.
  """
  lib_name = context.get("library")
  query_name = context.get("query")
  table_name = context.get("table")
  query_value = context.get("query_value")
  target_attr = context.get("target_attr")


  if lib_name is not None:
    sql_strings.mem_st["library"] = lib_name
  if query_name is not None:
    sql_strings.mem_st["query"] = query_name
  if table_name is not None:
    sql_strings.mem_st["table"] = table_name

  if target_attr and query_value is not None:
    setattr(sql_strings, target_attr, query_value)

# TODO: adaptar importlib.import_module al futuro árbol de Queries/
def select_query_from_library(target_attr=None):
  """
  Prompt the user to select a query library and query variable
  dynamically, resolve optional table placeholders, and persist
  the selection state via a shared context dictionary.
  """
  lib_selection = _resolve_query_library()
  if lib_selection is None:
    return None

  lib_name, module = lib_selection
  prev_query = sql_strings.mem_st.get("query")

  query_selection = _resolve_query_attribute(module, lib_name, prev_query=prev_query)
  if query_selection is None:
    return None

  query_name, query_value = query_selection

  context = {
    "library": lib_name,
    "query": query_name,
    "query_value": query_value,
    "target_attr": target_attr,
  }

  table_selection = _resolve_table_placeholder(context)
  if table_selection is None:
    return None

  resolved_query, table_name = table_selection
  context["query_value"] = resolved_query
  if table_name is not None:
    context["table"] = table_name

  _persist_query_selection(context)
  return resolved_query






def init_app():
  """
  1. Print the formatted message in columns.
  2. Retrieve the options dictionary mapping numbers to functions.
  3. Capture the user input option within a persistent loop.
  """  
  clear_screen()
  print(sql_strings.init_app)
  db_session.active_connection = db_session.connect_to_database()

  if db_session.active_connection is None:
    print(sql_strings.fail_con)
    return

  clear_screen()

  while True:
    active_db_label = db_session.get_active_db_label(db_session.active_connection)
    print(sql_strings.message.format(active_db=active_db_label))
    options = display_initiator.display_options()
    fn = input('>>> ')

    # Manejar la salida si el usuario pulsa 'q'
    if fn.lower() == 'q':
        print("Saliendo de SQLeasy...")
        if db_session.active_connection:
          db_session.active_connection.close()
          db_session.active_connection = None
        break

    # Ejecutar la opción seleccionada si existe en el diccionario
    if fn in options:
        clear_screen()
        exec(options[fn])
        last_query = sql_strings.mem_st.get("last_query")
        export_ops._handle_continue_or_export(last_query, data_ops.dump_html)
        clear_screen()
    else:
        print("Error: Opción no válida.")

