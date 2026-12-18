# -*- coding: utf-8 -*-
# Copyright (c) 2026 Raúl Vílchez Ruiz <raulmicrosistemas@gmail.com>
# Distributed under the terms of the MIT License.
# See LICENSE file in the project root for full license information.

# to left 'NULL' the '_id' field.
populate_table = """
    INSERT INTO dummy_table VALUES
    (NULL, 'Atolon Inc.', 'Address street, 42', 'Rollos de pelicula', 'metrajes a encargo', '666666666', '0'),
    (NULL, 'Telas asfalticas NG.', 'Address boulevard, 21', 'Obra publica', 'hoyos/hundimientos', '666000000', '1');
"""

# The Query:
insert_multiple_queries = """
  INSERT INTO clients_aux (name, address, industry, location, postal_code, email, notes, telephone, created, client_type, status)
  VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

insert_multiple_dummy = """
  INSERT INTO dummy_table (name, address, industry, location, postal_code, email, notes, telephone, created, client_type, status)
  VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

# DELETE DATA
delete_registry = """
    DELETE FROM clients
    WHERE id IN (298, 299, 300, 301, 302, 303)
"""

# a similar concept as the repo(repository).
delete_multiple = """
    DELETE FROM dummy_table WHERE dummy_id = 1;
    DELETE FROM dummy_table WHERE dummy_id = 2;
    DELETE FROM dummy_table WHERE dummy_id = 3;
"""

# TABLE INSERTS 
insert_clients_table = """
    ( NULL, 'correcaminos', 'addr', 'indust', 'loc', '08000', 'mail@str', 'notes', 600600600, now(), 1);
"""
# format CURRENT_TIMESTAMP: returns current date and time; YYYY-MM-DD hh:mm:ss.
insert_products = """
    ( NULL, 'name', '123AA89-99z', 'description', 1.99, 20, 16, 200.42, NULL, 1)
"""

insert_services = """
    (NULL, 'name', 12345AA-ff3R, 'description', 17.42, 20, 16, 200.42, 0)
"""

insert_offers = """
    (NULL, 10, 'name', 'description', 17.42, 25, 16, 200.17, 1)
"""

insert_bolsa_horas = """
    INSERT INTO bolsa_horas (
        client_id,
        num_documento,
        tipo_bolsa,
        horas_compradas,
        horas_consumidas,
        fecha_caducidad,
        status
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s);
"""