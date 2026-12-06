# Bitácora de uso de IA — Renta de equipo audiovisual

El uso de asistentes de IA está **permitido y debe declararse**. Esta bitácora no se califica por
la cantidad de uso, sino por la **calidad de tu juicio**: qué pediste, qué recibiste, qué estaba mal
y cómo lo comprobaste. Sin bitácora, todo código se considera no declarado.

## 1. Registro de interacciones

| # | Fecha | Grupo | Herramienta | Qué pediste (resumen del prompt) | Qué aceptaste / rechazaste / modificaste y por qué | Evidencia de verificación (prueba, mypy, traza, ejecución) |
|---|---|---|---|---|---|---|
| 1 | 2026-11-11 | E01 | ChatGPT | Ventajas y desventajas de cada tecnología. | Se eligió Tkinter + ttk por su integración con Python y sus componentes gráficos. | Se ejecutó py -3.13 -m tkinter y se abrió la ventana de prueba.|
| 2 | 2026-11-16 | E02 | ChatGPT | Explicación de los métodos ya implementados en contrato.py e implementación de Tarifable. | Acepté utilizar cotizar() para validar los días y delegar el cálculo a _calcular(), porque permite que cada subtipo defina su tarifa sin repetir la validación. | contrato.py; pruebas manuales: 900.0, 1044.0, 125.68 y MXN. pytest: 14 fallidas por TODO de grupos posteriores. |
| 3 | 2026-11-16 | E03 | ChatGPT | Explicación e implementación paso a paso de Clave.siguiente() y Clave.registrar()| Acepté la validación del formato PPP-0000, los contadores independientes por prefijo, el uso de threading.Lock y max() para impedir retrocesos. Corregí un error de transcripción en la comparación de letras. Rechacé ejecutar pruebas generales que fallarían por implementaciones pendientes | Pruebas manuales: es_valida() → True, False, False; siguiente() → CAM-0001, CAM-0002, AUD-0001; registrar() → CAM-0026, CAM-0027, AUD-0001. Pendientes: pruebas oficiales y concurrencia. |
| 4 | 2026-11-16 | E04 | ChatGPT | Explicación e implementación de la clase abstracta Equipo: inicialización y cálculo de tarifas. Solicité comprobaciones aisladas para evitar fallos esperados de E05–E16. | Acepté reutilizar Clave.siguiente(), Clave.registrar() y Tarifable.redondear(). Detecté y corregí una condición invertida (`clave is not None` en lugar de `clave is None`) que provocaba un TypeError. Incorporé isfinite() para rechazar precios no finitos y corregí el orden de importaciones señalado por Ruff. | Prueba funcional aislada correcta; NaN, inf y -inf rechazados con ValueError; mypy --strict: Success, no issues found; ruff check: All checks passed! |
| 5 | 2026-11-20 | E05 | ChatGPT | Explicación e implementación de Capacidad, Asegurable y Transportable. | Acepté  el análisis los mixins, la herencia múltiple y el uso cooperativo de super() en etiquetas(). | Pruebas funcionales en PyCharm. |
| 6 | 2026-11-21 | E05 | ChatGPT | Explicación de las propiedades de camara. | Se comprobó la validación de los atributos y acepte la creación de copias independientes. | Pruebas individuales de validación, tarifas y copia. |
| 7 | 2026-11-22 | E05 | ChatGPT | Análisis del MRO de Camara. | Se rechazó el orden de herencia inicialmente sugerido porque seleccionaba Equipo.recargo() en lugar de Asegurable.recargo(). | Se corrigió el orden de las clases base y se comprobó el recargo de 0.1. |
| 8 | 2026-11-23 | E05 | ChatGPT | Explicación e implementación de Iluminacion. | Acepté la validación de potencia_w antes de modificar el estado del objeto. | ValueError para valores inválidos, tarifa de 1092.00 y copia independiente. |
| 9 | 2026-11-24 | E05 | ChatGPT | Análisis e implementación de Audio y de su herencia múltiple. | Acepté  la validación de canales, el polimorfismo y la resolución explícita de recargo(). | Pruebas funcionales, inspección del MRO, Ruff y mypy satisfactorios. |
| 10 | 2026-11-25 | E06 | ChatGPT | Explicación e implementación de la clase abstracta Nivel y del patrón Singleton mediante __ new __(). | Acepté polimorfismo para definir los descuentos de Basico, Plata y Oro. | Pruebas funcionales de identidad mediante is y comprobación de los descuentos. |
| 11 | 2026-11-25 | E06 | ChatGPT | Implementación del inicializador de Productora y del constructor alternativo desde_texto(). | Acepté utilizar @classmethod y reutilizar Nivel.desde_nombre(). Corregí la llamada realizada sobre una cadena str en lugar de la clase Nivel. | Pruebas de creación de productoras y rechazo del nivel DIAMANTE mediante ValueError. Mypy satisfactorio después de la corrección. |
| 12 | 2026-11-25 | E06 | ChatGPT | Análisis e implementación de la propiedad clave de solo lectura y de las propiedades nombre y correo. | Acepté utilizar name mangling para __ clave y atributos no públicos por convención para _nombre y _correo. Corregí inconsistencias en los nombres de los atributos y errores de escritura. | Pruebas aisladas mediante object.__ new __(), vars(), fget y fset. Comprobación de AttributeError al intentar modificar clave y ValueError para datos inválidos. |
| 13 | 2026-11-26 | E06 | ChatGPT | Explicación e implementación de las propiedades nivel y descuento de Productora. | Acepté delegar el cálculo del descuento al objeto Nivel, evitando repetir la lógica de cada subtipo dentro de Productora. | Descuentos obtenidos: 0.0, 0.05 y 0.1. Pruebas de identidad, polimorfismo y cambio de nivel. Ruff y mypy satisfactorios. |
| 14 | 2026-11-26 | E06 | ChatGPT | Documentación de las clases, atributos, métodos especiales, getters y setters del módulo actor.py. | Incorporé docstrings para documentar responsabilidades, parámetros, retornos y excepciones según correspondiera. Utilicé pydoc para generar la documentación HTML. | Visualización del HTML en el navegador y comprobación mediante ast.get_docstring(), obteniendo una lista vacía de clases y métodos sin documentar. |
| 15 | 2026-11-27 | E06 | ChatGPT | Diagnóstico del bloqueo de mypy por el Control de aplicaciones de Windows. | Comprobé que el problema correspondía al entorno y no al código del proyecto. Instalé mypy 1.19.1 sin desactivar la protección de Windows. | Registro de Code Integrity, evento 3077; pip check sin dependencias rotas; mypy 1.19.1 y análisis estricto satisfactorio en siete archivos. |
| 16 | 2026-11-28 | E07 | ChatGPT | Explicación y análisis del diagrama de estados e implementación de TRANSICIONES. | Acepté representar las transiciones mediante un diccionario de tuplas, utilizar composición y propiedades de solo lectura. | Pruebas aisladas de transiciones.|
| 17 | 2026-11-28 | E07 | ChatGPT | Explicación e mplementación del inicializador de Renta. | Acepté reutilizar Clave para gestionar la identidad de las rentas. | TypeError durante la reconstrucción de una renta y diagnóstico truthy-function de mypy.|
| 18 | 2026-11-29 | E07 | ChatGPT | Análisis e implementación de agregar y cambiar_estado(). | Acepté utilizar threading.Lock para proteger las secciones críticas. Corregí la inconsistencia entre los nombres _candado y __candado. | AttributeError durante la creación de una línea. Corrección del nombre del atributo.|
| 19 | 2026-11-30 | E07 | ChatGPT | Analisis e implementación de antiguedad() y __ str __(). | Acepté recibir una fecha de referencia como argumento para facilitar las pruebas temporales y utilizar cadenas formateadas para representar la renta. | Comparaciones de str(r), r.__ str __() y cadenas formateadas satisfactorias. Mypy estricto sin errores. |
| 20 | 2026-12-01 | E07 | ChatGPT | Revisión de las pruebas oficiales correspondientes a E07. | Acepté ejecutar individualmente las pruebas 07 y 10 sin modificar pruebas_modelo.py ni adelantar implementaciones de E08. | Prueba 07: 1 passed in 0.31s. Prueba 10: 1 passed in 0.15s. Python 3.13.16. |
| 21 | 2026-12-01 | E08 | ChatGPT | Explicación e implementación paso a paso de los métodos importe(), subtotal(), descuento() y total(), incluyendo docstrings y pruebas aisladas. | Acepté reutilizar Equipo.cotizar(), Productora.descuento() y Tarifable.redondear() para evitar duplicar la lógica del dominio. Utilicé una expresión generadora con sum() y valor inicial 0.0 para conservar el tipo float en rentas sin líneas. | Pruebas aisladas, prueba oficial 08: 1 passed, 13 deselected. Ruff del modelo sin errores; mypy estricto sin errores en 23 archivos.  |
| 22 | 2026-12-02 | E09 | ChatGPT | Explicación e implementación de Inventario mediante agregación, diccionarios, `*args`, `**kwargs`, `match` y expresiones lambda. | Acepté almacenar referencias a los equipos mediante claves únicas para conservar la agregación, utilizar criterios combinables de búsqueda y ordenar mediante `sorted()` y lambda sin modificar el inventario.  | Pruebas manuales de inventario vacío, claves duplicadas, recuperación, eliminación, identidad de objetos, búsqueda combinada y ordenamiento estable. Ruff sin errores y mypy estricto sin errores en 23 archivos.  |
| 23 | 2026-12-03 | E10 | ChatGPT | Explicación e implementación de resumen_por_tipo() mediante una clase local Acumulador. | Acepté utilizar la clase local proporcionada por el profesor para contabilizar los equipos por tipo. Conservé sus métodos originales y creé una instancia nueva en cada llamada para evitar acumular cantidades de consultas anteriores. Complementé los docstrings de la clase local y sus métodos. | Prueba oficial 09: 1 passed, 13 deselected. Regresión: 7 passed, 7 deselected. Ruff sin errores y mypy estricto sin errores en 23 archivos. |
| 24 | 2026-12-04 | E11 | ChatGPT | Explicación e implementación de objetos invocables, composición de reglas, lambdas, clausuras y funciones de orden superior. | Acepté utilizar lambdas para componer reglas y crear predicados mediante clausuras. Utilicé comprensiones de listas para filtrar y transformar equipos.| Prueba oficial 11 aprobada en 0.16 s. Pytest general: 11 aprobadas y 3 fallidas por implementaciones pendientes. Ruff del módulo sin errores. |

## 2. Contraejemplos: errores del LLM que detectaste (mínimo 3)

Para cada uno: la afirmación o el código del LLM, por qué era incorrecto según el modelo de objetos
de Booch o la especificación, cómo lo detectaste (prueba sellada, mypy, traza manual) y la corrección.

| # | Grupo | Lo que propuso el LLM | Por qué era incorrecto | Cómo lo detectaste | Corrección aplicada |
|---|---|---|---|---|---|
| 1 | E05 | class Camara(Equipo, Asegurable): | El orden de las clases padre provocaba que Python seleccionara Equipo.recargo() antes que Asegurable.recargo(), devolviendo 0.0 en lugar de 0.1. | Se inspeccionó el MRO mediante __ mro __ y el origen del método mediante __ qualname __. Las pruebas devolvieron Equipo.recargo, 0.0 y ['asegurable']. | Se modificó la declaración a class Camara(Asegurable, Equipo):. Las nuevas pruebas devolvieron Asegurable.recargo, 0.1 y ['asegurable']. Posteriormente se aprobaron las pruebas selladas 04 y 05. |
| 2 | | | | | |
| 3 | | | | | |

## 3. Deducciones propias (sin IA)

Constantes y reglas que dedujiste de los ejemplos de la especificación (ESCALA, recargos, regla de
colisión, descuentos, transiciones, tabla `lineas`): procedimiento seguido y prueba que lo confirmó.

| Elemento | Hipótesis | Ejemplos usados | Resultado de la prueba |
|---|---|---|---|
| | | | |

## 4. Declaración

Declaro que puedo explicar y modificar, sin asistencia, cada línea de este repositorio.

Nombre: ______________________  Número de control: ____________  Fecha: __________
