# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.
from Queries.postgres import query_create_delete_db as db_queries
from Queries.postgres import query_create_delete_table as table_queries
from Queries.postgres import query_alter_tables as alter_queries
from Queries.postgres import query_insert_delete_data as insert_queries
from Queries.postgres import query_simple_queries as simple_queries
from Queries.postgres import query_update_tables as update_queries
from Queries.postgres import query_messages as messages_queries
from Queries.postgres import query_fix as fix_and_bugs
from Queries.postgres import query_clientsDB as dbClients
from Queries.postgres import api_queries as drv_query
from Tuplas import pymes as myTuple
from Filters import filter_clients_table as filters

# This File is a map of known queries. To add new ones, just define a new variable
# and place there your query as a simple string. At the same time, could be
# used as a configuration file.

################################################
######### operaciones compuestas ###############
################################################

# Dictionary for the memory state
# TODO: unificar claves de mem_st (library, query, last_query) o extraer el estado compartido fuera del mapa de consultas.
mem_st = {"library": None, "query": None, "table": None}

# Query to get the table's fields
get_fields = simple_queries.schema_query

# Proceso interno de baja de cliente
get_id = drv_query.check_name
api_status = drv_query.api_status
api_baja = drv_query.api_baja
api_doc = drv_query.api_doc
api_off = drv_query.api_offboarding

################################################
############## USER CONFIGURATION ##############
################################################

# VAULT
vault = '.hatch'

################################################
################### QUERIES ###################
################################################

# Default query. LIBRERÍA: query_simple_queries
simple = simple_queries.single_client

# SHOW DATABASES
show = simple_queries.user_databases

# CREATE DATABASE
create_db = db_queries.create_db

# DELETE DATABASE
delete_db = db_queries.delete_db

# CREATE TABLE
create_table = dbClients.create_client_onboarding

# DELETE TABLE
delete_table = table_queries.delete_table

# DELETE MULTIPLE TABLES
delete_multiple_tables = table_queries.delete_multiple_tables

# ALTER TABLES
alter_table = alter_queries.table_alters

# Populate tables. LIBRERÍA: query_insert_delete_data
p_table = insert_queries.populate_table

# Delete data. LIBRERÍA: query_insert_delete_data
delete_entry = insert_queries.delete_registry

# Insert multiple values. LIBRERÍA: query_insert_delete_data
insert_multiple = insert_queries.insert_multiple_queries

# To update data. LIBRERÍA: query_update_tables
update_query = update_queries.update_id

# Fix and bugs. LIBRERÍA: query_fix_psg
fix_entry = fix_and_bugs.fix_id

# LIBRERÍA: Tuplas
val = myTuple.val

# Filters LIBRARY: Filters
repeated_names = filters.name_matching

################################################
############### APPLICATION MESAGES ############
################################################
msg_map = {
    'init_app': messages_queries.init_app,
    'message': messages_queries.message,
    'chosedB': messages_queries.chosedB,
    'test_message': messages_queries.test_message,
    'atention': messages_queries.atention,
    'cancel_action': messages_queries.cancel_action,
    'selectDb': messages_queries.selectDb,
    'wrongDb': messages_queries.wrongDb,
    'fail_con': messages_queries.connection_failed,
    'typeName': messages_queries.typeName,
    'onboarding': messages_queries.onboarding_template_header,
    'printing': messages_queries.print_query,
    'reason': messages_queries.offboarding_reason,
    'notes': messages_queries.offboarding_notes
}

for key, value in msg_map.items():
    globals()[key] = value