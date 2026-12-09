============
Demo BCN.cat
============

:url: https://github.com/AjuntamentdeBarcelona


Unificar una consulta real a los datos abiertos de Barcelona con tu propia arquitectura (**SQLeasy**) para renderizar una salida web limpia como carta de presentación técnica en:
 `[https://github.com/raul-dev2025](https://github.com/raul-dev2025)`.

No estás enseñando "teoría" ni código suelto, sino una **solución de extremo a extremo (end-to-end)**: extracción vía API/SQL, procesamiento/persistencia con tu motor y visualización final lista para negocio.

Aquí tienes cómo estructurar esa demostración de portfolio para que sea visual, profesional y fácil de desplegar (incluso gratis con **GitHub Pages**):


1. El flujo técnico de la demo
==============================

1. **Extracción desde Open Data BCN (`datastore_search_sql`):**
Lanzas una consulta SQL directa contra un dataset público interesante de Barcelona (por ejemplo, actividades económicas, locales comerciales en planta baja o empresas emergentes/startups del ecosistema local) respetando el límite de peticiones.


2. **Procesamiento y consulta con `SQLeasy`:**
Ingestas esos registros en tu base de datos y utilizas tu propia librería (`SQLeasy`) para filtrar, limpiar o cruzar los datos (por ejemplo, agrupar por distrito o sector y descartar registros incompletos).
3. **Generación de tabla HTML estática / dashboard ligero:**
Un script en Python toma el resultado de tu consulta en `SQLeasy` y genera un archivo `index.html` con una tabla limpia, buscador/filtro rápido y enlaces directos a tu repositorio.


2. Qué aporta cada pieza frente a un cliente o reclutador
=========================================================

| Componente de la Demo | Qué demuestra técnicamente |
| --- | --- |
| **Consumo de `datastore_search_sql**` | Dominio de APIs REST reales, consultas SQL remotas y manejo de límites de tasa (*rate limiting*).

 |
| **Motor `SQLeasy**` | Capacidad de diseñar arquitectura propia, desacoplar lógica de negocio y gestionar bases de datos con código limpio. |
| **Salida en tabla HTML + GitHub Pages** | Orientación a producto: convertir datos crudos en una interfaz legible sin depender de servidores complejos. |
| **Logs y automatización** | Rigor en producción (trazabilidad en archivos `.log`, manejo de errores y cero ruido en consola). |


3. Cómo presentarlo en tu GitHub (`raul-dev2025`)
=================================================


* **En el `README.md` del repositorio:** Incluye una captura de pantalla de la tabla HTML generada, el diagrama breve del flujo (`Open Data BCN API -> SQLeasy -> HTML Report`) y el enlace en vivo si activas **GitHub Pages** en la carpeta `/docs` o raíz.
* **En tus correos de prospección:** En lugar de pedir una reunión "en frío", puedes incluir una línea discreta en tu firma o cierre: *"Puedes ver un ejemplo práctico de cómo estructuramos y visualizamos datos empresariales de Barcelona en nuestro repositorio: [github.com/raul-dev2025](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Fraul-dev2025)"*.


Cómo encaja la demo en SQLeasy
==============================


Cuando retomes la demo, puedes plantearla precisamente así: consultar un dataset de actividad o tejido empresarial vía datastore_search_sql, volcarlo y filtrarlo en SQLeasy, y generar una tabla HTML limpia con los registros segmentados. Si en el futuro decides usar esos resultados para prospección, te darán el quién y el dónde de forma estructurada, y ya veréis cómo completar los datos de contacto.   