# Renta de equipo audiovisual

Miniproyecto individual de 4 semanas · Tecnologías de Programación · Maestría en Sistemas Computacionales · TecNM, Instituto Tecnológico de Orizaba.

---

## Dominio

Una casa de renta de equipo audiovisual presta cámaras, luminarias y equipo de audio a productoras por días. Requiere controlar inventario, rentas, descuentos por nivel de cliente y detectar rentas que excedan el plazo pactado.

| Elemento | Concreción |
|---|---|
| Base abstracta | `Equipo` |
| Subtipos | `Camara` [CAM], `Iluminacion` [ILU], `Audio` [AUD] |
| Capacidades | `Asegurable`, `Transportable` |
| Actor | `Productora` [PRD] con niveles BASICO / PLATA / ORO |
| Transacción | `Renta` [REN] con `Renta.Linea` anidada |
| Catálogo | `Inventario` |
| Fachada | `ServicioRentas` (plazo: 3 días) |

## Instrucciones

### Entorno de desarrollo

- Python 3.13.16.
- PyCharm.
- Tkinter y ttk.
- SQLite.
- Git y GitHub.

### Instalación en Windows

```powershell
py -3.13 -m venv .venv313
.\.venv313\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

### Pruebas de aceptación y calidad

```powershell
python -m pytest pruebas_modelo.py -q
ruff check .
mypy --strict renta_audiovisual
```

### Ejecución de la interfaz gráfica

```powershell
python -m renta_audiovisual.ui.tkinter_app
```

El repositorio incluye el archivo `datos.db`, que contiene los datos de demostración del sistema.

### Documentación

- [Documentación HTML generada mediante Pydoc](docs/pydoc/)
- [Bitácora de uso de inteligencia artificial](BITACORA_IA.md)
- [Diagramas UML y archivos PlantUML](diagramas/)

---

## Video de demostración (OBLIGATORIO)

El video presenta el funcionamiento de la interfaz gráfica y las principales operaciones del sistema de renta de equipo audiovisual.

**[▶ Ver video de demostración en Google Drive](https://drive.google.com/file/d/1jlVphKuW1wPjKh9hCIE3YiE9akU_6vvc/view?usp=sharing)**

---

## Justificación de la tecnología de UI

Para el desarrollo de la interfaz gráfica del sistema de renta de equipo audiovisual se seleccionó **Tkinter con ttk**, utilizando Python 3.13.

La elección se fundamenta en los siguientes aspectos:

1. **Integración con Python:** Tkinter forma parte de la biblioteca estándar de Python, por lo que no requiere instalar un framework gráfico adicional.

2. **Componentes de interfaz:** el módulo `ttk` proporciona widgets temáticos como botones, formularios, listas y `Treeview`, que permiten visualizar el inventario, las productoras y las rentas.

3. **Separación de responsabilidades:** la interfaz se comunica con `app.controlador`, evitando incluir consultas SQL o reglas de negocio en las ventanas.

4. **Manejo de concurrencia:** los eventos generados por el monitor se reciben mediante una cola y se procesan desde el hilo de la interfaz utilizando `after()` cada 500 milisegundos, de acuerdo con la especificación del proyecto.

5. **Mantenimiento y aprendizaje:** esta tecnología permite desarrollar una aplicación de escritorio sin introducir la complejidad adicional de un servidor web, facilitando la comprensión del código.

**Conclusión:** Tkinter con ttk cumple los requisitos de interfaz establecidos para el miniproyecto y permite concentrar el desarrollo en el modelo de objetos, la persistencia y la concurrencia.

**Referencia:** Python Software Foundation. *tkinter — Python interface to Tcl/Tk*. Documentación oficial de Python 3.13.

https://docs.python.org/3.13/library/tkinter.html

## Decisiones de diseño

### 1. Abstracción mediante Tarifable y Equipo

Se utiliza `Tarifable` como clase base abstracta para establecer un contrato común de cotización.

El método `cotizar()` valida los días y delega el cálculo a `_calcular()`. La clase `Equipo` concentra el comportamiento común de los equipos, mientras que los subtipos implementan sus propios factores y atributos específicos.

### 2. Herencia múltiple y resolución de la colisión de recargo()

Las capacidades `Asegurable` y `Transportable` permiten reutilizar comportamientos mediante herencia múltiple.

Las clases concretas utilizan las siguientes declaraciones:

- `Camara(Asegurable, Equipo)`.
- `Iluminacion(Transportable, Equipo)`.
- `Audio(Asegurable, Transportable, Equipo)`.

En `Audio` se sobrescribe explícitamente `recargo()` para sumar los recargos de ambas capacidades y evitar que el orden de resolución de métodos seleccione únicamente uno de ellos.

### 3. Composición mediante Renta.Linea

`Linea` se define como una clase anidada dentro de `Renta` porque representa un elemento perteneciente a una transacción específica.

La renta controla la incorporación, modificación y eliminación de sus líneas. Cada línea mantiene una referencia al equipo correspondiente, sin controlar el ciclo de vida de dicho equipo.

### 4. Patrón Singleton en Nivel

Los niveles BASICO, PLATA y ORO utilizan el patrón Singleton para reutilizar una instancia por nivel.

Cada subtipo encapsula su porcentaje de descuento y permite aplicar el comportamiento correspondiente mediante polimorfismo.

### 5. Agregación mediante Inventario

`Inventario` administra una colección de equipos identificados por claves únicas.

Se utiliza agregación porque los equipos pueden existir independientemente del catálogo. Esta estructura permite realizar consultas, búsquedas, ordenamientos y resúmenes sin alterar innecesariamente los objetos almacenados.

### 6. Fachada y separación de responsabilidades

`ServicioRentas` funciona como fachada y coordina las operaciones del modelo, los repositorios, los eventos y el monitor.

La interfaz gráfica utiliza `Controlador` como intermediario para acceder al servicio. De esta manera, las ventanas no ejecutan consultas SQL ni implementan directamente las reglas del dominio.

### 7. Persistencia mediante repositorios

Los repositorios encapsulan el acceso a SQLite y la reconstrucción de los objetos del dominio.

Las transacciones permiten confirmar las operaciones satisfactorias mediante `commit()` y revertir los cambios mediante `rollback()` cuando ocurre una excepción.

### 8. Concurrencia y reloj inyectable

El monitor utiliza una tarea periódica y mecanismos de sincronización para proteger las operaciones compartidas.

La inyección del reloj permite comprobar las reglas temporales sin esperar el transcurso real de los días.

### 9. Patrón Observador

El servicio notifica los eventos a los oyentes registrados.

La interfaz utiliza `OyenteCola` para recibir las notificaciones y procesarlas desde el hilo gráfico mediante `after()`, evitando que el hilo del monitor manipule directamente los widgets.

### 10. Persistencia del historial de eventos

Se incorporó una tabla de eventos y un repositorio específico para conservar las notificaciones después de cerrar la aplicación.

El historial almacena la fecha y hora, el tipo de evento y su descripción.

### 11. Integridad de las operaciones CRUD

Se incorporaron operaciones de modificación y eliminación de equipos, productoras, rentas y líneas.

Estas operaciones respetan las restricciones del dominio, las relaciones entre registros y los estados de las rentas.

Se protege la información tarifaria de los equipos asociados a rentas y los descuentos de las productoras vinculadas con transacciones.

Las líneas únicamente pueden modificarse o eliminarse cuando la renta permanece ABIERTA.

## Decisiones deducidas (pensamiento crítico)

Las siguientes decisiones documentan las reglas obtenidas a partir de los ejemplos de la sección 6 de la especificación, su contraste con la implementación y las pruebas realizadas.

Durante el desarrollo se utilizó asistencia de inteligencia artificial, cuyo uso, verificaciones y contraejemplos se encuentran registrados en [BITACORA_IA.md](BITACORA_IA.md).

### 1. Escala de Camara

**Hipótesis contrastada:** el factor de la cámara depende linealmente de su resolución y utiliza una escala de 100.

**Ejemplos utilizados:**

| Precio base | Días | Resolución (MP) | Tarifa esperada |
|---:|---:|---:|---:|
| 1800.00 | 2 | 24 | 4910.40 |
| 1800.00 | 3 | 8 | 6415.20 |
| 1800.00 | 1 | 100 | 3960.00 |

Al dividir la tarifa entre el precio base y los días se obtiene el multiplicador total.

Para 24 MP:

```text
4910.40 / (1800 × 2) = 1.364
```

Para 100 MP:

```text
3960.00 / (1800 × 1) = 2.20
```

La diferencia entre ambos multiplicadores permite obtener la pendiente del comportamiento lineal:

```text
(2.20 - 1.364) / (100 - 24) = 0.011
```

El multiplicador correspondiente a un atributo igual a cero es:

```text
1.364 - (0.011 × 24) = 1.10
```

Por lo tanto:

```text
ESCALA = 1.10 / 0.011 = 100
```

**Resultado:** `Camara.ESCALA = 100`.

**Prueba de confirmación:** pruebas de aceptación 04 y 05, además de las comprobaciones funcionales del grupo E05.

### 2. Escala de Iluminacion

**Hipótesis contrastada:** el factor de iluminación depende linealmente de su potencia y utiliza una escala de 2000.

**Ejemplos utilizados:**

| Precio base | Días | Potencia (W) | Tarifa esperada |
|---:|---:|---:|---:|
| 400.00 | 2 | 600 | 1092.00 |
| 400.00 | 3 | 50 | 1291.50 |
| 400.00 | 1 | 2000 | 840.00 |

Aplicando el mismo procedimiento:

```text
1092 / (400 × 2) = 1.365

840 / (400 × 1) = 2.10

Pendiente:
(2.10 - 1.365) / (2000 - 600) = 0.000525

Multiplicador inicial:
1.365 - (0.000525 × 600) = 1.05

ESCALA = 1.05 / 0.000525 = 2000
```

**Resultado:** `Iluminacion.ESCALA = 2000`.

**Prueba de confirmación:** pruebas de aceptación 04 y 05 y comprobación funcional de la tarifa de 1092.00 MXN.

### 3. Escala de Audio

**Hipótesis contrastada:** el factor del equipo de audio depende linealmente del número de canales y utiliza una escala de 32.

**Ejemplos utilizados:**

| Precio base | Días | Canales | Tarifa esperada |
|---:|---:|---:|---:|
| 600.00 | 2 | 8 | 1725.00 |
| 600.00 | 3 | 1 | 2134.69 |
| 600.00 | 1 | 32 | 1380.00 |

```text
1725 / (600 × 2) = 1.4375

1380 / (600 × 1) = 2.30

Pendiente:
(2.30 - 1.4375) / (32 - 8) = 0.0359375

Multiplicador inicial:
1.4375 - (0.0359375 × 8) = 1.15

ESCALA = 1.15 / 0.0359375 = 32
```

**Resultado:** `Audio.ESCALA = 32`.

**Prueba de confirmación:** pruebas de aceptación 04 y 05 y comprobaciones funcionales de E05.

### 4. Recargos de las capacidades

**Hipótesis contrastada:** cada capacidad aporta un recargo porcentual constante sobre la tarifa.

A partir de los multiplicadores iniciales obtenidos en las deducciones anteriores:

```text
Asegurable:
1.10 - 1 = 0.10

Transportable:
1.05 - 1 = 0.05
```

| Capacidad | Recargo |
|---|---:|
| Asegurable | 10 % |
| Transportable | 5 % |

La fórmula general implementada es:

```text
factor = 1 + atributo / ESCALA

tarifa = precio_base × dias × factor × (1 + recargo)
```

El resultado se redondea a dos decimales.

**Prueba de confirmación:** pruebas de aceptación 04 y 05.

**Contraejemplo del LLM:** inicialmente se propuso `Camara(Equipo, Asegurable)`. La inspección del MRO permitió detectar que se seleccionaba `Equipo.recargo()` y se obtenía 0.0 en lugar de 0.1.

La corrección consistió en declarar `Camara(Asegurable, Equipo)`.

Este contraejemplo se encuentra documentado en la sección 2 de `BITACORA_IA.md`.

### 5. Regla de colisión de recargo() en Audio

**Hipótesis contrastadas:**

- Aplicar únicamente uno de los recargos.
- Sumar ambos recargos.
- Combinar ambos recargos multiplicativamente.

Para un equipo de audio con precio base de 600 MXN, dos días y ocho canales:

| Hipótesis | Tarifa obtenida |
|---|---:|
| Únicamente Asegurable (10 %) | 1650.00 |
| Únicamente Transportable (5 %) | 1575.00 |
| Suma de recargos (15 %) | 1725.00 |
| Combinación multiplicativa (15.5 %) | 1732.50 |

El resultado esperado en la especificación es 1725.00 MXN.

**Resultado:** la regla correcta consiste en sumar ambos recargos.

```python
return Asegurable.recargo(self) + Transportable.recargo(self)
```

**Prueba de confirmación:** pruebas de aceptación 04 y 05 y comprobaciones de herencia múltiple del grupo E05.

### 6. Descuentos de los niveles

**Hipótesis contrastada:** cada nivel aplica un porcentaje constante de descuento sobre el subtotal de la renta.

La especificación proporciona los siguientes resultados para un subtotal de 2000 MXN:

| Nivel | Subtotal | Total esperado | Descuento |
|---|---:|---:|---:|
| BASICO | 2000.00 | 2000.00 | 0 % |
| PLATA | 2000.00 | 1900.00 | 5 % |
| ORO | 2000.00 | 1800.00 | 10 % |

El porcentaje se obtiene mediante:

```text
descuento = (subtotal - total) / subtotal
```

**Resultado:**

- `Basico.descuento()`: 0.0.
- `Plata.descuento()`: 0.05.
- `Oro.descuento()`: 0.10.

**Prueba de confirmación:** comprobaciones funcionales de E06 y prueba de aceptación 08 para los importes de las rentas.

### 7. Tabla de transiciones

**Hipótesis contrastada:** las transiciones pueden representarse mediante un diccionario que relaciona cada estado con una tupla de estados permitidos.

**Evidencia utilizada:** diagrama de estados y reglas de transición de la especificación.

| Estado actual | Estados permitidos |
|---|---|
| ABIERTA | EN_CURSO, CANCELADA |
| EN_CURSO | CERRADA, CANCELADA |
| CERRADA | Ninguno |
| CANCELADA | Ninguno |

Los estados CERRADA y CANCELADA son terminales.

**Resultado:** se implementó la constante `TRANSICIONES` en `Renta`, conservando las validaciones dentro del modelo.

**Prueba de confirmación:** comprobaciones aisladas de E07 y pruebas de aceptación 07 y 10.

### 8. Diseño de la tabla lineas

**Hipótesis de diseño:** las líneas deben almacenarse en una tabla independiente que represente la composición con la renta y conserve una referencia al equipo.

Se implementó la siguiente estructura:

```sql
CREATE TABLE IF NOT EXISTS lineas (
    id INTEGER PRIMARY KEY,
    renta TEXT NOT NULL REFERENCES rentas(clave)
        ON DELETE CASCADE,
    equipo TEXT NOT NULL REFERENCES equipos(clave)
        ON DELETE RESTRICT,
    dias INTEGER NOT NULL
        CHECK (typeof(dias) = 'integer' AND dias >= 1)
);
```

**Justificación:**

- `id`: llave primaria independiente.
- `renta`: llave foránea que representa la composición.
- `ON DELETE CASCADE`: evita que existan líneas huérfanas al eliminar una renta.
- `equipo`: llave foránea hacia el inventario de equipos.
- `ON DELETE RESTRICT`: protege los equipos relacionados con transacciones.
- `dias`: restringe los valores a números enteros mayores o iguales a uno.

La persistencia de las líneas se realiza dentro de la transacción correspondiente al guardado de la renta.

**Prueba de confirmación:** comprobaciones de E13 sobre integridad referencial, persistencia de la composición y atomicidad, además de las comprobaciones posteriores de las operaciones CRUD.

## Diagramas UML

Los diagramas representan la estructura y el comportamiento del sistema después de completar las implementaciones.

### Diagrama de clases actualizado

![Diagrama de clases](diagramas/Actualizado%20Diagrama_de_clases.png)

[Consultar archivo PlantUML](diagramas/clases.puml)

### Diagrama de paquetes actualizado

![Diagrama de paquetes](diagramas/Actualizado%20Diagrama_de_paquetes.png)

[Consultar archivo PlantUML](diagramas/paquetes.puml)

### Diagrama de estados

![Diagrama de estados](diagramas/Actualizado%20Diagrama_de_estados.png)

[Consultar archivo PlantUML](diagramas/estados.puml)

---

## Capturas

La interfaz gráfica se organiza en cinco pestañas que permiten administrar los registros y consultar la información del sistema.

### 1. Inventario de equipos

Registro, consulta, modificación y eliminación de equipos audiovisuales.

![Inventario de equipos](docs/capturas/Equipos.png)

### 2. Administración de productoras

Registro, consulta, modificación y eliminación de productoras, incluyendo sus niveles de descuento.

![Administración de productoras](docs/capturas/Productoras.png)

### 3. Administración de rentas

Apertura de rentas, administración de líneas y cambios de estado conforme a las reglas del dominio.

![Administración de rentas](docs/capturas/Rentas.png)

### 4. Reportes del sistema

Visualización del conteo por estado, ingresos por tipo de equipo, equipos más rentados y ticket promedio.

![Reportes del sistema](docs/capturas/Reportes.png)

### 5. Historial de eventos

Consulta de las notificaciones generadas por las operaciones del sistema y almacenadas en SQLite.

![Historial de eventos](docs/capturas/Eventos.png)

### 6. Alerta del monitor

Demostración de una alerta correspondiente a una renta EN_CURSO que supera el plazo establecido.

La comprobación se realizó utilizando un reloj inyectable y una copia temporal de la base de datos, sin alterar los datos definitivos de entrega.

![Alerta del monitor](docs/capturas/Alerta_monitor.png)

---

## Alcance de las extensiones

Además de los requisitos originales, se incorporaron operaciones CRUD, persistencia del historial de eventos y mejoras en la presentación de reportes.

El historial conserva los eventos generados desde la incorporación de su persistencia. Las operaciones del dominio y el almacenamiento de sus eventos se realizan en transacciones separadas.

La edición de líneas utiliza índices y comprobaciones de selección desactualizada. No constituye un mecanismo de control de versiones para múltiples clientes concurrentes.

## Requisitos de entrega

1. Todo en Git salvo el video (su enlace se encuentra arriba).
2. Al menos un commit por grupo E02–E16 y etiquetas `s1`, `s2`, `s3`.
3. Diagrama de clases ACTUALIZADO en `diagramas/` y `BITACORA_IA.md` completa.
4. `datos.db` con ≥ 6 equipos, 3 productoras y 4 rentas (una por estado).
5. El docente ejecutará SU copia original de `pruebas_modelo.py`.
