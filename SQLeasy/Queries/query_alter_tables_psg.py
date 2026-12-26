# ALTER TABLES, There are no defaults, security, stability... reasons.
table_alters = """
  ALTER TABLE dummy_table
  ADD FOREIGN KEY(clients)
  REFERENCES clients(client_id)
  ON DELETE SET NULL;
"""

alt_size_type = """
  ALTER TABLE dummy_db.dummy_table
  CHANGE COLUMN dummy_industry dummy_industry VARCHAR(30) NULL DEFAULT NULL;
"""

# The initial value for AUTO_INCREMENT variable.
# WARNING, Drop the table data before doing this action, otherwise
# 'the re-indexing action' will start the counter bihind the last
# greater value. If the last entry shows 42(index), it will start
# from there; 43.
counter = """
  ALTER TABLE dummy_table
  AUTO_INCREMENT = 1;
"""

# Key column 'clients' doesn't exist in table'
# This is because the table bills hasn't the column name 'clients'
# Conclusion: to make a relationship between tables, you should had
# been planned before, what the table is used for. This is a fun-ky problem.
# Now you need to add an extra field, for each table you want to relate
# with a main table.
# Solution: add first and move later.
# Add a new column
add_column = """
  ALTER TABLE alta_cliente
  ADD COLUMN fecha_baja TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;
"""

# Move an existing column. 
# Move the column col_name to a new column and preserve the column name -that
# is the name repetition, and place it AFTER other_col_name. The INT argument
# states the data type. The following NULL points to the default expresion,
# in this case nothing. The remaining two vars 'DEFAULT NULL' i'm not sure
# default could means 'default charset' and 'NULL' stands for collation; in
# case to not be defined, results in NULL. SOLO mySQL/MariaDB.
move_column = """
  ALTER TABLE budgets
  CHANGE COLUMN col_name col_name INT NULL DEFAULT NULL AFTER last_column;
"""

# Change the column name.
rename_column = """
  ALTER TABLE dummy
  CHANGE COLUMN old_col new_col INT NULL DEFAULT NULL ;
"""

offers_alters = """
  ALTER TABLE offers
  ADD FOREIGN KEY(client)
  REFERENCES clients(client_id)
  ON DELETE SET NULL;
"""

orders_alters = """
  ALTER TABLE orders
  ADD FOREIGN KEY(client)
  REFERENCES clients(client_id)
  ON DELETE SET NULL;
"""

inter = """
  ALTER TABLE intervenciones RENAME COLUMN intervencion_id TO id;
"""

rename_table = """
  ALTER TABLE public.clients_temp RENAME TO clients;
"""

# FK; Foreign Key
# Related bind to a table
restore_fks = """
  BEGIN;
  
  ALTER TABLE public.offers
    DROP CONSTRAINT offers_client_id_fkey,
    ADD CONSTRAINT offers_client_id_fkey
      FOREIGN KEY (client_id) REFERENCES public.clients (id) ON DELETE SET NULL;
  
  ALTER TABLE public.intervenciones
    DROP CONSTRAINT intervenciones_client_id_fkey,
    ADD CONSTRAINT intervenciones_client_id_fkey
      FOREIGN KEY (client_id) REFERENCES public.clients (id) ON DELETE SET NULL;
  
  ALTER TABLE public.iguala
    DROP CONSTRAINT iguala_client_id_fkey,
    ADD CONSTRAINT iguala_client_id_fkey
      FOREIGN KEY (client_id) REFERENCES public.clients (id) ON DELETE CASCADE;
  
  ALTER TABLE public.urgencias
    DROP CONSTRAINT urgencias_client_id_fkey,
    ADD CONSTRAINT urgencias_client_id_fkey
      FOREIGN KEY (client_id) REFERENCES public.clients (id) ON DELETE SET NULL;
  
  ALTER TABLE public.bolsa_horas
    DROP CONSTRAINT bolsa_horas_client_id_fkey,
    ADD CONSTRAINT bolsa_horas_client_id_fkey
      FOREIGN KEY (client_id) REFERENCES public.clients (id) ON DELETE CASCADE;
  
  COMMIT;
"""

restore_lifecycle_fks = """
  BEGIN;

  ALTER TABLE public.alta_cliente
    DROP CONSTRAINT IF EXISTS alta_cliente_client_id_fkey,
    ADD CONSTRAINT alta_cliente_client_id_fkey
      FOREIGN KEY (client_id) REFERENCES public.clients (id) ON DELETE CASCADE;

  ALTER TABLE public.baja_cliente
    DROP CONSTRAINT IF EXISTS baja_cliente_client_id_fkey,
    ADD CONSTRAINT baja_cliente_client_id_fkey
      FOREIGN KEY (client_id) REFERENCES public.clients (id) ON DELETE RESTRICT;

  ALTER TABLE public.intervenciones
    DROP CONSTRAINT IF EXISTS intervenciones_contrato_cliente_id_fkey,
    ADD CONSTRAINT intervenciones_contrato_cliente_id_fkey
      FOREIGN KEY (contrato_cliente_id) REFERENCES public.alta_cliente (id) ON DELETE SET NULL;

  COMMIT;
"""