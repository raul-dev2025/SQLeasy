# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.
import os
import display_initiator_psg as display_initiator, knownQueries_psg as sql_strings
import client_onboarding as singup
import db_session, io_ops, data_ops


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
        input("\nPresiona Enter para continuar...")
        clear_screen()
    else:
        print("Error: Opción no válida.")

def persist_tuples(tuples_data, filepath):
  """
  Garantiza la integridad absoluta recreando el archivo por completo en cada ejecución.
  Delega en el SO la gestión de atributos físicos y almacena los datos bajo 'val'.
  """
  os.makedirs(os.path.dirname(filepath), exist_ok=True)

  with open(filepath, mode="w", encoding="utf-8") as f:
    f.write("val = (\n")
    for name, email in tuples_data:
      f.write(f"   ({repr(name)}, {repr(email)}),\n")
    f.write(")\n")

  print(f"Integridad consolidada: Archivo recreado en {filepath} con {len(tuples_data)} registros.")

