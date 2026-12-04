===========================
Proceso de Alta de Clientes
===========================

Propósito y Contexto
====================

El presente documento establece el diseño técnico y las reglas de negocio para el flujo interactivo de alta de clientes (``client_onboarding.py``). Este diseño sustituye el enfoque inicial de inyección directa de tuplas por un sistema controlado, orientado a garantizar la integridad y consistencia de los datos antes de su persistencia en base de datos.

Asimismo, la arquitectura ha sido concebida bajo el principio de **separación de responsabilidades**, desacoplando la lógica de validación y normalización de la capa de entrada/salida. Esto permite operar hoy mediante edición asistida en archivo (``Tuplas/pymes.py``) y consola, y reutilizar el mismo núcleo de negocio en una futura interfaz web (HTML) o capa API sin reescribir las reglas.


Reglas de Negocio y Consistencia de Datos
=========================================

1. **Unicidad de operación:** Cada proceso de alta gestiona **un único cliente** a la vez.
2. **Obligatoriedad estricta:** Todos los campos visibles en el formulario de alta son obligatorios. No se permiten campos nulos (``None``) ni cadenas vacías tras el saneamiento inicial.
3. **Distinción de cliente efectivo (``status``):** Aunque en base de datos un contacto pueda inicializarse con ``status = False``, durante el proceso de alta este campo se fuerza automáticamente a ``True`` para identificarlo como cliente activo a todos los efectos.
4. **Gestión de marcas temporales (``CURRENT_TIMESTAMP``):**

   * En la tabla ``clients``, el campo ``created`` se asigna mediante ``CURRENT_TIMESTAMP`` en base de datos tanto en la inserción (``query_client``) como en la actualización de un registro existente (``update_client``).
   * En la tabla ``alta_cliente``, el campo ``fecha_alta`` se asigna igualmente mediante ``CURRENT_TIMESTAMP`` en ``insert_client_onboarding``.
   * Ninguno de estos campos temporales se solicita al usuario.

5. **Detección de duplicados:** Antes de insertar en ``clients``, se verifica si el cliente ya existe por ``name`` o ``email`` (``existing_client``) para decidir entre una actualización (``UPDATE``) o una nueva inserción (``INSERT``), procediendo posteriormente al registro en ``alta_cliente``.
6. **Puente entre formulario visible (13 campos) y registro interno (14 elementos):** La plantilla expone 9 campos editables de ``clients`` y 4 de ``alta_cliente`` (13 campos en total). Al normalizar se inyecta ``status = True`` para completar los 10 parámetros de cliente y los 14 elementos totales (``ONBOARDING_TUPLE_LENGTH = 14``, dividido en ``10`` y ``4``) que espera la capa de preparación y persistencia.

Esquema de Campos y Reglas de Normalización
===========================================

Para simplificar la interacción y evitar errores de manipulación, el formulario expuesto al usuario omite los campos gestionados por el sistema (``created``, ``status``, ``client_id``, ``fecha_alta``).

Bloque de Cliente (``clients``)
-------------------------------

.. list-table:: Especificación de Campos y Reglas de Validación
   :header-rows: 1
   :widths: 15 35 50

   * - Campo
     - Descripción / Ayuda en Plantilla
     - Regla de Normalización y Validación
   * - **name**
     - Nombre o razón social del cliente.
     - Recorte de espacios extremos (``.strip()``). Conserva mayúsculas/minúsculas originales.
   * - **address**
     - Dirección fiscal o principal.
     - Recorte de espacios extremos (``.strip()``). Conserva mayúsculas/minúsculas originales.
   * - **industry**
     - Sector o actividad económica.
     - ``.strip().lower()`` para estandarizar búsquedas y agrupaciones.
   * - **location**
     - Localidad o ciudad.
     - ``.strip().lower()`` para evitar duplicados por capitalización.
   * - **postal_code**
     - Código postal de 5 dígitos (ej. ``08320``, ``08080``).
     - Validación estricta de formato de 5 dígitos (``^\d{5}$``). Se mantiene como cadena de texto (``str``) para preservar ceros a la izquierda.
   * - **email**
     - Correo electrónico de contacto.
     - ``.strip().lower()`` y validación de estructura básica de correo.
   * - **notes**
     - Notas generales sobre el cliente.
     - Recorte de espacios extremos (``.strip()``). Conserva formato original.
   * - **telephone**
     - Teléfono de contacto.
     - Eliminación de espacios, puntos y guiones (conservando dígitos y prefijo internacional si aplica).
   * - **client_type**
     - Tipología de cliente. Valor de referencia: ``pyme``. Sugerencias: ``autonomo``, ``gran_empresa``, ``ong``, o categoría libre.
     - Campo abierto con ``pyme`` como valor por defecto. Se aplica ``.strip().lower()``.

Bloque de Alta (``alta_cliente``)
---------------------------------

.. list-table:: Especificación de Campos de Servicios y Reglas
   :header-rows: 1
   :widths: 20 40 40

   * - Campo
     - Descripción / Ayuda en Plantilla
     - Regla de Normalización y Validación
   * - **tipo_servicio**
     - Tipo de servicio contratado en el alta.
     - Recorte de espacios extremos (``.strip()``).
   * - **referencia**
     - Código o referencia del alta o expediente.
     - Recorte de espacios extremos (``.strip()``). Conserva mayúsculas/siglas originales.
   * - **estado**
     - Estado inicial del expediente de alta.
     - ``.strip().lower()`` para consistencia de estados.
   * - **observaciones**
     - Observaciones específicas del alta.
     - Recorte de espacios extremos (``.strip()``). Conserva formato original.


Arquitectura Modular (``client_onboarding.py``)
===============================================

La arquitectura se divide en una capa de entrada, validación y normalización (por incorporar paso a paso) y una capa transaccional de persistencia ya implementada en ``client_onboarding.py``.

``build_onboarding_template()``
-------------------------------

* **Responsabilidad:** Generar la plantilla de entrada de datos en formato de diccionario literal de Python, acompañada de comentarios explicativos por campo (formato de código postal, ejemplos de ``client_type``, reglas de limpieza, etc.).
* **Justificación del formato diccionario:** Frente a una tupla posicional pura, un diccionario literal (``{"campo": "valor", ...}``) evita errores por reordenación accidental durante la edición manual y permite una evaluación segura mediante ``ast.literal_eval``.

``parse_onboarding_input(raw_data)``
------------------------------------

* **Responsabilidad:** Leer y validar la estructura de entrada (ya sea extraída de ``Tuplas/pymes.py`` o recibida desde una futura petición HTTP/HTML).
* **Validaciones:** Verifica que la estructura sea un diccionario válido, que contenga exactamente las 13 claves esperadas y que ningún valor sea ``None`` o una cadena vacía. Devuelve errores estructurados sin acoplarse a ``print()``.

``normalize_onboarding_data(data)``
-----------------------------------

* **Responsabilidad:** Aplicar las transformaciones y validaciones de negocio definidas en la Sección 3 (saneamiento de teléfono, verificación de los 5 dígitos del código postal, conversión selectiva a minúsculas, asignación de ``pyme`` por defecto si procede) e inyectar ``status = True`` para formar el registro de 14 elementos.
* **Salida:** Diccionario limpio y normalizado (o estructura de 14 elementos) listo para la capa de preparación.

``find_existing_client_id(cursor, client_params)`` (Implementada)
-----------------------------------------------------------------

* **Responsabilidad:** Consulta ``existing_client`` por ``name`` y ``email`` desde ``client_params`` para determinar si el cliente es nuevo (``None``), coincide con un único registro (``int``) o tiene múltiples coincidencias (lanza ``ValueError``).

``prepare_onboarding_data(record)`` (Implementada)
--------------------------------------------------

* **Responsabilidad:** Extrae y valida un registro de 14 elementos (``ONBOARDING_TUPLE_LENGTH = 14``) y lo divide en ``client_params`` (``10`` elementos, ``ONBOARDING_SPLIT_INDEX = 10``) y ``onboarding_params`` (``4`` elementos).

``insert_client(cursor, client_params)`` y ``insert_client_onboarding_record(cursor, client_id, onboarding_params)`` (Implementadas)
------------------------------------------------------------------------------------------------------------------------------

* **Responsabilidad:** Ejecutan ``query_client`` e ``insert_client_onboarding`` respectivamente y devuelven el ``id`` generado (o lanzan ``RuntimeError`` si no se devuelve fila).

``register_client_onboarding(connection, record)`` (Implementada)
-----------------------------------------------------------------

* **Responsabilidad:** Orquesta la transacción atómica sobre ``clients`` (``update_client`` si existe o ``query_client`` si es nuevo) y ``alta_cliente``, realizando ``commit`` al finalizar o delegando el ``rollback`` y diagnóstico a ``handle_pg_error`` ante cualquier fallo.


5. Preparación para Futura Interfaz HTML
========================================

Gracias a esta estructura:
* Los metadatos de cada campo (etiqueta, ayuda contextual, valor por defecto) definidos para ``build_onboarding_template()`` podrán reutilizarse directamente para renderizar atributos HTML (``label``, ``placeholder``, ``title``, ``required``).
* Las funciones ``parse_onboarding_input()`` y ``normalize_onboarding_data()`` actuarán como capa de validación en el servidor al recibir los datos de un formulario web, manteniendo idénticas garantías de integridad que en el entorno de consola.