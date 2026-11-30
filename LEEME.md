# Yau Digital 5.0 – Gestión documental inteligente

## Instalación en Windows (XAMPP)
1. Cierra la versión anterior (puerto 8765). Descomprime este ZIP en otra carpeta.
2. Inicia Apache y MySQL en XAMPP. Abre http://localhost/phpmyadmin y pulsa Importar.
3. Importa `database/yau_digital_v5.sql`. Crea una BD nueva `yau_digital_v5`, sin borrar la BD anterior. No importes `test_schema.sql`.
4. Ejecuta `iniciar.bat` (Python 3.10–3.13 recomendado; internet para instalar dependencias). Usuario admin, contraseña YauDemo2026!. Abre http://127.0.0.1:8765. No requiere htdocs.
5. Para reentrenar, detén el servidor y ejecuta `entrenar_modelo.bat`; vuelve a iniciar.

Configuración por defecto: MySQL/MariaDB 127.0.0.1:3306, root, contraseña vacía. Variables opcionales YAU_DB_HOST, YAU_DB_PORT, YAU_DB_USER, YAU_DB_PASSWORD, YAU_DB_NAME. `configurar_bd.bat` es importación opcional para XAMPP instalado en C:\xampp sin contraseña; no hace falta si importaste en phpMyAdmin.

## Demostración en 4 pasos
- Ciudadano: registra una constancia y adjunta `docs/ejemplo_documento.pdf` (ficticio). Guarda el código y clave.
- Personal municipal: inicia sesión, abre Bandeja inteligente, busca el código. Ve riesgo de resolución fuera del plazo y datos automáticos (fecha, tipo, carga, plazo, documentos pendientes, observaciones). Los vencidos se atienden primero, luego los riesgos altos. Actualiza análisis para obtener valores actuales.
- Revisa el PDF, marca documentación verificada, cambia estado y escribe un mensaje. Vuelve al portal, consulta con código y clave. Los avisos se refrescan cada 5 segundos mientras la consulta está abierta. Si está observado, puedes adjuntar otro PDF.
- Consulta Áreas y retrasos y Modelo predictivo. Para currículo ficticio, adjunta el mismo PDF y coloca requisitos como Manejo de Excel y Gestión documental; TF-IDF localiza fragmentos para revisión humana, no selecciona personas automáticamente.

## Modelo
Random Forest (140 árboles). Datos sintéticos: 2 400 expedientes históricos simulados, 1 800 entrenamiento, 600 prueba. Etiqueta: el tiempo total de resolución simulado supera el plazo. No se usa el tiempo final como entrada. Exactitud 85,5%, precisión 90,44%, sensibilidad 90,24%, F1 90,34%. Los plazos son ilustrativos, no oficiales; el porcentaje es una estimación del clasificador, no una probabilidad calibrada. Los vencimientos son hechos, no predicciones. Las variables se limitan a rangos del entrenamiento. Datos reales, validación temporal y calibración serían necesarios antes de desplegar.

## Organización
frontend (HTML/CSS/JS), backend (API, conexión y persistencia), ml (entrenamiento/inferencia), models (joblib/métricas), data (CSV), database (SQL MySQL y esquema SQLite de pruebas), tests (prueba de integración), docs (PDF ficticio y diagrama), evidencias (capturas y resultados). La tabla `cases` conserva un campo histórico llamado `impact` que en esta versión representa observaciones previas; `case_details.observations` es la fuente de verdad.

## Alcance
Prototipo local, no usar datos personales reales. Sesión local, acceso administrativo, consultas parametrizadas, códigos privados. PDF se almacena en BD y se verifica manualmente; no se comprueba autenticidad ni se ejecuta OCR. No hay correo, SMS o integración institucional; avisos en portal. La prueba se ejecutó con SQLite aislada y navegador mediante puente de prueba; no se verificó XAMPP en Windows. Antes de producción: HTTPS, gestión de permisos granular, auditoría, copias, protección de datos, políticas de conservación y revisión de seguridad.
