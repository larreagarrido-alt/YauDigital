# Yau Digital 5.0

Prototipo local de gestión documental municipal con bandeja inteligente, seguimiento ciudadano y un modelo de riesgo de retraso.

## Acceso de demostración

| Campo | Valor |
| --- | --- |
| Usuario | `admin` |
| Contraseña | `YauDemo2026!` |

Estas son credenciales de demostración. La contraseña inicial puede configurarse con `YAU_PASSWORD` antes del primer inicio con una base de datos nueva.

## Instalación rápida en Windows

**Obligatorio:** importa la base de datos antes de ejecutar la aplicación. El archivo SQL crea `yau_digital_v5` y sus tablas.

1. Instala Python 3.10–3.13 y XAMPP.
2. Inicia MySQL en XAMPP. Abre `http://localhost/phpmyadmin`, pulsa **Importar**, selecciona [`database/yau_digital_v5.sql`](database/yau_digital_v5.sql) y ejecuta la importación.
3. Ejecuta `iniciar.bat`.
4. Abre `http://127.0.0.1:8765` e inicia sesión con los datos de demostración anteriores.

La conexión predeterminada usa MySQL/MariaDB en `127.0.0.1:3306`, usuario `root` y contraseña vacía. Para otra configuración, usa `YAU_DB_HOST`, `YAU_DB_PORT`, `YAU_DB_USER`, `YAU_DB_PASSWORD` y `YAU_DB_NAME`.

## Funciones

- Registro y seguimiento de solicitudes con código y clave privada.
- Bandeja municipal con estados, documentos y avisos.
- Estimación de riesgo de retraso mediante Random Forest entrenado con datos sintéticos.
- Revisión asistida de currículos, sujeta a decisión humana.

Para la guía completa, el flujo de demostración y las limitaciones del prototipo, consulta [LEEME.md](LEEME.md).
