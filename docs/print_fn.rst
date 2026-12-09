==========================
Función print() con pandas
==========================


1. Deducción de ``p_list`` (función auxiliar con guardianes)
============================================================

Una función dedicada (por ejemplo para resolver ``p_list`` a partir de la consulta SQL y las filas obtenidas) aplica los guardianes en orden y devuelve una lista de nombres de columna o ``None``:

* **Guardián de filas válidas:** si ``rows`` es ``None`` o está vacío (``len(rows) == 0``), devuelve ``None`` de inmediato; sin filas no hay datos que alinear.
* **Guardián de consulta compuesta /** ``JOIN``: si la consulta contiene ``JOIN`` o involucra varias tablas, en este primer escalón devuelve ``None`` para evitar mezclar esquemas antes de la iteración dedicada a consultas compuestas.
* **Guardián de** ``SELECT *`` **sobre una tabla:** si la consulta es un ``SELECT *`` directo sobre una sola tabla (como ``default_query`` o ``single_client`` sobre ``clients``), extrae el nombre de esa tabla tras ``FROM``.

* **Consulta de metadatos y validación de longitud:** obtiene las columnas de esa tabla en su orden posicional real (siguiendo el enfoque de ``information_schema.columns`` ya usado en ``show_table``, adaptado a la tabla detectada). Antes de devolverlas, comprueba que ``len(columns) == len(rows[0])``; si no coinciden o falla la consulta de metadatos, devuelve ``None``.

* **Respaldo del primer nivel:** cualquier otro patrón (como columnas explícitas, alias o expresiones complejas) devuelve ``None`` en este primer escalón hasta que abordemos el siguiente nivel.


2. Gestión de ``last_query`` en sesión
======================================

Al ejecutar una consulta de lectura, se centraliza la actualización de ``last_query`` (por ejemplo dentro de ``mem_st``):

* **Cuando hay filas devueltas:** guarda ``sql`` (la consulta ejecutada), ``rows`` (las filas obtenidas) y ``p_list`` (el resultado de la función de deducción, que será la lista de columnas o ``None``).
* **Cuando no hay filas o se ejecuta una operación sin lectura:** resetea ``last_query`` a ``None`` (o limpia ``rows`` y ``p_list``) para no dejar cabeceras ni datos de una consulta anterior.


3. Impresión normal y opción ``"p"`` antes de continuar
=======================================================

* **Impresión habitual sin cambios:** tras ejecutar la consulta, se siguen imprimiendo los resultados tal como hace la aplicación ahora.

* **Gancho previo a la pausa:** justo antes de ``"Presiona Enter para continuar..."``, se comprueba si ``last_query`` existe y tiene ``rows`` no vacías.

* **Acción** ``"p"``: solo en ese caso se muestra la opción de pulsar ``p`` para exportar/imprimir en HTML; si el usuario pulsa ``p``, se toma ``last_query["rows"]`` y ``last_query["p_list"]`` para construir el ``DataFrame``, generar ``dump.html`` y llamar a la vista estilizada, y después se continúa con la pausa normal. Si no hay filas o hubo error, se omite el mensaje de ``"p"`` y se va directo a ``"Presiona Enter para continuar..."``.



