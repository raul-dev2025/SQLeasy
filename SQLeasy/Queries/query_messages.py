################################################
############### APPLICATION MESAGES ############
################################################
init_app = """
  === DB Session initialization ===
"""

message = """
  Active database: {active_db}

  You can do the following actions:
      1. Test connection        5. ConnectionDB         9. Insert into Table
      2. Start a new query      6. List Databases       10. Erase from Table
      3. Create DataBase        7. Create Table         11. Python structures
      4. Delete DataBase        8. Delete Table         12. Prepare Mails
      42. Client Onboarding                             99. [Alert] Offboarding
                q. Exit                    0. Check duplicate records
"""

print_query = """
  Active database: {active_db}

                q. Exit                    p. Print last query
"""

chosedB = """
    Create a new database by entering a name
    'q' or empty to cancel.
"""

test_message = """
    This is a test message with formated text, ready to get displayed \
    by the namespace.
"""

atention = """
  ATENTION! This action can NOT be UNDONE.
  Do you want to proceed?
"""

connection_failed = """
  No se pudo establecer la conexión inicial. Saliendo...
"""

cancel_action = """
  The process was canceled by the user.
"""

selectDb = """
      Chose one of the available Databases first
      by typing one, from the following list.
      If the Database does not exist, create one before this action.
"""

wrongDb = """
  Error; The database you typed it does not exist.
  Create one or choose another !
"""

typeName = """
  Write the DataBase name:
"""

onboarding_template_header = """
  # CP 5 digitos ej. 05020 - Email y notas generales
  # Telefono sin espacios, puntos ni guiones - Tipo ref: pyme (autonomo, gran_empresa, ong o libre)
  # tipo_servicio - factura, pedido, iguala, bolsa horas...
  # num_documento, número del documento
"""

# mensajes para el proceso de baja de cliente
client_not_found = """
  No se ha encontrado ningún cliente que coincida
  con {client}.
"""

generic_unknown = """
  No se dispone de información o el registro
  para {client} está vacío o no consta.
"""

process_completed = """
  El proceso de baja para {client} se ha
  completado correctamente.
"""

unexpected_error = """
  Ha ocurrido un error inesperado al procesar la baja de {client}.
"""

offboarding_reason = """
  Indica el motivo de la baja para {client}:
"""

offboarding_notes = """
  Indica las observaciones para la baja de {client}
    (o déjalo vacío si no aplica):
"""