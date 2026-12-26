default_backup = """
  BACKUP DATABASE name
  TO DISK = 'filepath';
"""

# backups only the change
differential = """
  BACKUP DATABASE name
  TO DISK = 'D:\buckups\testDB.bak'
  WITH DIFFERENTIAL;
"""

# Backup de tabla
table_backup = """
  CREATE TABLE dummy_backup
    AS SELECT *
    FROM dummy
"""

backup_table = """
  CREATE TABLE clients_temp
  AS SELECT name, address, industry, location, postal_code, email, notes, telephone, created, client_type, status 
  FROM clients
  ORDER BY id;
"""

recreate_table = """
  {table_name}
"""

dump_aux_data = """
  INSERT INTO clients_aux
  (name, address, industry, location, postal_code, email, notes, telephone, created, client_type, status)
  SELECT name, address, industry, location, postal_code, email, notes, telephone, created, client_type, status FROM clients_temp;
"""

# Backup de tabla
table_backup = """
  CREATE TABLE dummy_backup
    AS SELECT *
    FROM dummy
"""