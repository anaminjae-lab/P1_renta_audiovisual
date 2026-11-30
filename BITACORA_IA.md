# Bitácora de uso de IA — Renta de equipo audiovisual

El uso de asistentes de IA está **permitido y debe declararse**. Esta bitácora no se califica por
la cantidad de uso, sino por la **calidad de tu juicio**: qué pediste, qué recibiste, qué estaba mal
y cómo lo comprobaste. Sin bitácora, todo código se considera no declarado.

## 1. Registro de interacciones

| # | Fecha | Grupo | Herramienta | Qué pediste (resumen del prompt) | Qué aceptaste / rechazaste / modificaste y por qué | Evidencia de verificación (prueba, mypy, traza, ejecución) |
|---|---|---|---|---|---|---|
| 1 | 2026-11-11 | E01.2 | ChatGPT | Ventajas y desventajas de cada tecnología. | Se eligió Tkinter + ttk por su integración con Python y sus componentes gráficos. | Se ejecutó py -3.13 -m tkinter y se abrió la ventana de prueba.|
| 2 | 2026-11-16 | E02 | ChatGPT | Explicación de los métodos ya implementados en contrato.py e implementación de Tarifable. | Acepté utilizar cotizar() para validar los días y delegar el cálculo a _calcular(), porque permite que cada subtipo defina su tarifa sin repetir la validación. | contrato.py; pruebas manuales: 900.0, 1044.0, 125.68 y MXN. pytest: 14 fallidas por TODO de grupos posteriores. |
| 3 | 2026-11-16 | E03 | ChatGPT | Explicación e implementación paso a paso de Clave.siguiente() y Clave.registrar()| Acepté la validación del formato PPP-0000, los contadores independientes por prefijo, el uso de threading.Lock y max() para impedir retrocesos. Corregí un error de transcripción en la comparación de letras. Rechacé ejecutar pruebas generales que fallarían por implementaciones pendientes | Pruebas manuales: es_valida() → True, False, False; siguiente() → CAM-0001, CAM-0002, AUD-0001; registrar() → CAM-0026, CAM-0027, AUD-0001. Pendientes: pruebas oficiales y concurrencia. |
| 4 | 2026-11-16 | E04 | ChatGPT | Explicación e implementación de la clase abstracta Equipo: inicialización y cálculo de tarifas. Solicité comprobaciones aisladas para evitar fallos esperados de E05–E16. | Acepté reutilizar Clave.siguiente(), Clave.registrar() y Tarifable.redondear(). Detecté y corregí una condición invertida (`clave is not None` en lugar de `clave is None`) que provocaba un TypeError. Incorporé isfinite() para rechazar precios no finitos y corregí el orden de importaciones señalado por Ruff. | Prueba funcional aislada correcta; NaN, inf y -inf rechazados con ValueError; mypy --strict: Success, no issues found; ruff check: All checks passed! |
| 5 | 2026-11-20 | E05 | ChatGPT | Explicación e implementación de Capacidad, Asegurable y Transportable. | Acepté  el análisis los mixins, la herencia múltiple y el uso cooperativo de super() en etiquetas(). | Pruebas funcionales en PyCharm. |
| 6 | 2026-11-21 | E05 | ChatGPT | Explicación de las propiedades de camara. | Se comprobó la validación de los atributos y acepte la creación de copias independientes. | Pruebas individuales de validación, tarifas y copia. |
| 7 | 2026-11-22 | E05 | ChatGPT | Análisis del MRO de Camara. | Se rechazó el orden de herencia inicialmente sugerido porque seleccionaba Equipo.recargo() en lugar de Asegurable.recargo(). | Se corrigió el orden de las clases base y se comprobó el recargo de 0.1. |
| 8 | 2026-11-23 | E05 | ChatGPT | Explicación e implementación de Iluminacion. | Acepté la validación de potencia_w antes de modificar el estado del objeto. | ValueError para valores inválidos, tarifa de 1092.00 y copia independiente. |
| 9 | 2026-11-24 | E05 | ChatGPT | Análisis e implementación de Audio y de su herencia múltiple. | Acepté  la validación de canales, el polimorfismo y la resolución explícita de recargo(). | Pruebas funcionales, inspección del MRO, Ruff y mypy satisfactorios. |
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
