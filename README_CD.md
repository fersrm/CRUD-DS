# Laboratorio CD: Django, GitHub Actions, Render Free y Neon Free

Esta copia continúa el CRUD del ZIP adjunto. No incluye .env, base de datos, historial Git ni credenciales. No reemplaza su repositorio ni migra sus datos. Reutilice su repositorio de curso y revise los cambios mediante un PR.

## 1. Preparar y comprobar localmente

- Conserve su versión funcional de requirements.txt. La del adjunto se conserva en UTF-8. Si una versión no está disponible para su Python, corrija el lock con una instalación limpia, repita las pruebas y registre el cambio.
- requirements-render.txt agrega Gunicorn, WhiteNoise y psycopg. Sus rangos son de ejemplo: congele las versiones resueltas antes de una entrega reproducible.
- Active Python 3.12 y el entorno virtual. Configure SECRET_KEY local mediante .env. Nunca use la clave ficticia de CI en Render.

```bash
python -m pip install -r requirements-render.txt
python manage.py test --settings=core.ci_settings
```

El proyecto adjunto tenía 7 pruebas de seguridad. Esta copia agrega 2 pruebas de healthz. CI debe mostrar 9, salvo que el grupo haya añadido otras. No se certifica un despliegue en cuentas reales desde este material.

Si ya tienen ci.yml, conserven sus controles y adapten las dependencias y los settings. El nombre superior debe ser name: CI para que cd.yml escuche esa ejecución. No sustituyan pruebas, lint ni auditorías existentes.

## 2. Crear la base de laboratorio

En Neon, elija Free y cree un proyecto PostgreSQL con datos ficticios. Seleccione una región cercana a Render. Copie la cadena de conexión que recomienda su panel y mantenga sus parámetros TLS. Guárdela como DATABASE_URL solo en Render. No use la base del curso en CI.

Una base vacía necesita migraciones y cuentas nuevas. migrate crea el esquema, no importa el SQLite anterior. Si necesita datos, planifique la migración por separado.

## 3. Crear el Web Service en Render

Conecte únicamente el repositorio requerido. Elija Web Service, runtime Python 3, rama main y compute Free. Esta práctica usa el runtime Python nativo: Docker queda como variante posterior.

- Build Command: bash scripts/build_render.sh
- Start Command: bash scripts/start_render.sh
- Health Check Path: /healthz/
- Auto-Deploy: Off, para que el hook de GitHub controle la publicación.
- La copia contiene .python-version con 3.12. Use la misma familia que CI y confirme compatibilidad de las dependencias.

Configure estas variables en Render antes del primer despliegue:

| Variable | Valor |
| --- | --- |
| DJANGO_SETTINGS_MODULE | core.render_settings |
| SECRET_KEY | Una clave nueva, aleatoria y privada |
| DATABASE_URL | Cadena de Neon con TLS |

RENDER_EXTERNAL_HOSTNAME y RENDER_GIT_COMMIT son variables de Render. No las invente ni reemplace manualmente. El código limita ALLOWED_HOSTS al dominio proporcionado por Render y configura HTTPS. Para añadir dominio propio, ajuste hosts y orígenes autorizados.

Para el alta inicial de la cuenta docente, agregue temporalmente BOOTSTRAP_ADMIN=true, DJANGO_SUPERUSER_USERNAME y DJANGO_SUPERUSER_PASSWORD (contraseña fuerte privada). El inicio crea la cuenta solo si no existe. Entre a /admin/, cree las cuentas ficticias necesarias y retire las tres variables de bootstrap. Guardar las variables puede producir otro despliegue inicial de configuración.

Haga el primer despliegue de configuración y compruebe /healthz/ y /login/. Este bootstrap es manual. Las publicaciones posteriores de código siguen CI y CD.

## 4. Configurar GitHub

En Render, Settings > Deploy Hook, copie la URL sin mostrarla en clases. En GitHub, Settings > Secrets and variables > Actions:

- Secret: RENDER_DEPLOY_HOOK_URL = URL completa del hook.
- Variable: RENDER_APP_URL = https://SU-SERVICIO.onrender.com (sin /healthz/).

No hace falta un PAT de GitHub ni la contraseña de Neon en el workflow de CD. El archivo usa permissions: {} y no descarga ni ejecuta código de un PR.

Agregue .github/workflows/cd.yml mediante PR. El archivo debe quedar en la rama predeterminada main. Proteja main con revisión y CI como en la guía anterior. Tras el merge, CI vuelve a probar el commit de main. CD publica ese head_sha, no un main que pudo avanzar.

## 5. Demostrar el ciclo

1. Cambie un texto visible de una plantilla desde feature/cd-demo. No cambie el esquema para la primera prueba.
2. Abra el PR y espere CI verde. Revise y fusione como en la guía en pareja.
3. Observe CI de main y luego CD. Un CI de PR no publica.
4. Render registra una revisión nueva. /healthz/ debe responder status ok y revision igual al SHA aprobado.
5. Entre al CRUD, cree un producto ficticio y compruebe autorización. Verifique que el producto siga tras otro despliegue.
6. En otro PR introduzca una aserción fallida. Observe que CI falla y el job deploy queda skipped. Corrija y revise antes de fusionar.

Guarden SHA, ejecución CI, ejecución CD, evento de Render y resultado funcional. El hook aceptado solo demuestra que comenzó una solicitud. El workflow espera la revisión correcta y una consulta a la base. La prueba del CRUD y sus permisos sigue siendo necesaria.

## 6. Límites y recuperación

- Render Free entra en reposo tras inactividad y tiene disco efímero. Neon conserva los datos fuera del servicio. No guardar SQLite ni subidas de usuarios en Render local.
- El cliente cliente_api/app.js conserva el ejemplo local. Para esta primera demo use el CRUD Django del mismo origen. Un cliente web externo requiere URL API HTTPS y orígenes CORS/CSRF autorizados; no use asteriscos.
- Las migraciones se ejecutan al iniciar, para este laboratorio de una instancia. Una migración puede cambiar la base antes de que el nuevo código esté sano. Use cambios compatibles y respaldo previo. En una arquitectura mayor, use una fase de migración controlada y credenciales separadas.
- check --deploy puede emitir advertencias: leerlas y resolverlas según el contexto. Un comando que termina en 0 con advertencias no certifica seguridad.
- Si falla CD, revise el primer error en Actions y luego Events/Logs en Render. Puede seguir viva la revisión anterior. Compare SHA.
- Para recuperar un cambio de código, cree un PR de git revert, pase CI y deje que CD publique la corrección. El revert no revierte el esquema ni recupera datos. Los incidentes requieren evaluar base y compatibilidad.
- Free tiene cuotas y condiciones variables. Verifique que ambos servicios sigan en Free. Este material no garantiza elegibilidad de cuenta ni solicita una contratación.

## Entrega continua con aprobación (variante)

Si su plan y visibilidad de GitHub permiten reviewers de Environment, cree laboratorio, configure revisores y añada environment: laboratorio al job deploy. El job esperará aprobación antes de acceder a los secretos del entorno. Sin reviewers, escribir environment o usar Run workflow no crea una aprobación independiente. La versión entregada usa despliegue automático tras CI de main.

## Fuentes

Consultadas el 8 de diciembre de 2026.
https://render.com/docs/free
https://render.com/docs/deploy-hooks
https://render.com/docs/deploy-django
https://render.com/docs/health-checks
https://render.com/docs/python-version
https://render.com/docs/environment-variables
https://neon.com/docs/guides/django
https://neon.com/docs/introduction/plans
https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run
https://docs.github.com/en/actions/reference/security/secure-use
https://help.pythonanywhere.com/pages/SSHAccess/
