=================
El módulo **ast**
=================


El módulo **ast** (Abstract Syntax Tree) de Python permite a los programas procesar el código fuente de Python en forma de una estructura de árbol sintáctico. Esto resulta útil para realizar análisis estáticos de código, herramientas de refactorización, linters o para evaluar datos de forma controlada.

A continuación se detallan sus conceptos principales y el uso de los métodos solicitados, sin utilizar bloques de código según tus preferencias:


1. Qué es el módulo ``ast``
===========================

Cuando Python ejecuta un archivo o un comando, primero compila el código fuente en un Árbol de Sintaxis Abstracta (AST). Cada nodo de este árbol representa una construcción sintáctica del lenguaje (una variable, una función, un bucle, una operación matemática, etc.). El módulo ``ast`` permite inspeccionar, modificar o generar estos árboles mediante código Python.


2. El método ``ast.literal_eval``
=================================

**Propósito:** Evalúa de forma segura una cadena de texto o un nodo AST que contenga una única expresión literal de Python. Los tipos permitidos son exclusivamente literales básicos: cadenas, números, tuplas, listas, dicts, booleanos y ``None``.

**Por qué es importante (Seguridad):** A diferencia de la función incorporada ``eval()``, que puede ejecutar cualquier código arbitrario y representa un grave riesgo de seguridad si procesas datos de fuentes externas o usuarios, ``ast.literal_eval`` lanza una excepción (``ValueError``) si se le pasa código ejecutable o funciones. Solo acepta datos estáticos.

**Cómo se utiliza:** Se importa el módulo (``import ast``) y se le pasa directamente la cadena que contiene la estructura literal. Por ejemplo, al evaluar la cadena ``"['a', 'b', 123]"`` mediante ``ast.literal_eval("['a', 'b', 123]")``, Python devuelve una lista real de Python en lugar de una simple cadena de texto, de forma completamente segura. Si intentaras evaluar una función o una llamada como ``"os.system('rm -rf /')"``, lanzará un error de tipo ``ValueError``.


3. El método ``ast.parse``
==========================

**Propósito:** Toma código fuente de Python en formato de texto (una cadena larga) y lo analiza sintácticamente para convertirlo en un árbol AST completo (``ast.Module``).

**Parámetros principales:**

* **source:** La cadena de texto con el código fuente que deseas analizar.
* **mode:** Define qué tipo de estructura esperas analizar.
* El modo por defecto es ``'exec'``, diseñado para bloques de código completos o módulos enteros.
* El modo ``'eval'`` se utiliza cuando quieres analizar una única expresión que devuelve un valor (por ejemplo, ``"2 + 2"``).
* El modo ``'single'`` se usa para una sola sentencia interactiva (como en el intérprete de la consola).

**Cómo se utiliza:** Importas el módulo (``import ast``) y ejecutas ``ast.parse("x = 10 + 5")``. El resultado no es el valor ``15``, sino un objeto de tipo ``ast.Module`` que contiene la jerarquía de nodos (una asignación de nombre ``x``, un operador binario de suma, etc.). A partir de este árbol, puedes recorrer los nodos utilizando herramientas como ``ast.walk()`` o creando clases que hereden de ``ast.NodeVisitor`` para inspeccionar o transformar el código antes de compilarlo de nuevo.