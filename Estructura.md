Folder PATH listing for volume OS
Volume serial number is BC12-B6AC
C:.
|   .env.example
|   .gitattributes
|   .gitignore
|   ARTEFACTO.md
|   ARTEFACTO_2.md
|   docker-compose.yml
|   Estructura.md
|   INFORME.md
|   PENDIENTES.md
|   REGLAS.md
|   
+---backend_django
|   |   .dockerignore
|   |   Dockerfile
|   |   manage.py
|   |   requirements.txt
|   |   
|   +---api
|   |   |   apps.py
|   |   |   reglas.py
|   |   |   __init__.py
|   |   |   
|   |   +---comun
|   |   |       autenticacion.py
|   |   |       errores.py
|   |   |       http.py
|   |   |       pedidos.py
|   |   |       perfil.py
|   |   |       tokens.py
|   |   |       validaciones.py
|   |   |       __init__.py
|   |   |       
|   |   +---integraciones
|   |   |       oauth_cliente.py
|   |   |       __init__.py
|   |   |       
|   |   +---models
|   |   |       auditoria.py
|   |   |       menu.py
|   |   |       pedido.py
|   |   |       sesion.py
|   |   |       usuario.py
|   |   |       __init__.py
|   |   |       
|   |   +---repositorios
|   |   |       cocina_repositorio.py
|   |   |       cuenta_repositorio.py
|   |   |       estado_repositorio.py
|   |   |       historial_repositorio.py
|   |   |       local_repositorio.py
|   |   |       login_repositorio.py
|   |   |       menu_repositorio.py
|   |   |       pedido_repositorio.py
|   |   |       plato_repositorio.py
|   |   |       porcion_repositorio.py
|   |   |       usuario_repositorio.py
|   |   |       __init__.py
|   |   |       
|   |   +---rutas
|   |   |       cocina_rutas.py
|   |   |       cuenta_rutas.py
|   |   |       estado_rutas.py
|   |   |       historial_rutas.py
|   |   |       local_rutas.py
|   |   |       login_rutas.py
|   |   |       menu_rutas.py
|   |   |       oauth_rutas.py
|   |   |       pedido_rutas.py
|   |   |       plato_rutas.py
|   |   |       porcion_rutas.py
|   |   |       sesion_rutas.py
|   |   |       __init__.py
|   |   |       
|   |   +---servicios
|   |   |       cocina_servicio.py
|   |   |       cuenta_servicio.py
|   |   |       estado_servicio.py
|   |   |       historial_servicio.py
|   |   |       local_servicio.py
|   |   |       login_servicio.py
|   |   |       menu_servicio.py
|   |   |       oauth_servicio.py
|   |   |       pedido_servicio.py
|   |   |       plato_servicio.py
|   |   |       porcion_servicio.py
|   |   |       sesion_servicio.py
|   |   |       __init__.py
|   |   |       
|   |   \---tests
|   |           base.py
|   |           test_carrito.py
|   |           test_cocina.py
|   |           test_estado.py
|   |           test_historial.py
|   |           test_local.py
|   |           test_login.py
|   |           test_menu.py
|   |           test_oauth.py
|   |           test_pedido.py
|   |           test_perfil.py
|   |           test_plato.py
|   |           test_porcion.py
|   |           test_refresco.py
|   |           test_registro.py
|   |           test_sesion.py
|   |           test_tokens.py
|   |           __init__.py
|   |           
|   \---config
|           settings.py
|           settings_test.py
|           test_runner.py
|           urls.py
|           wsgi.py
|           __init__.py
|           
+---backend_flask
|   |   .dockerignore
|   |   Dockerfile
|   |   requirements.txt
|   |   wsgi.py
|   |   
|   +---api
|   |   |   config.py
|   |   |   __init__.py
|   |   |   
|   |   +---comun
|   |   |       autenticacion.py
|   |   |       base_datos.py
|   |   |       errores.py
|   |   |       http.py
|   |   |       tokens.py
|   |   |       __init__.py
|   |   |       
|   |   +---repositorios
|   |   |       historial_repositorio.py
|   |   |       metricas_repositorio.py
|   |   |       __init__.py
|   |   |       
|   |   +---rutas
|   |   |       historial_rutas.py
|   |   |       metricas_rutas.py
|   |   |       __init__.py
|   |   |       
|   |   \---servicios
|   |           historial_servicio.py
|   |           metricas_servicio.py
|   |           __init__.py
|   |           
|   \---tests
|           base.py
|           test_historial.py
|           test_metricas.py
|           __init__.py
|           
+---db
|   +---init
|   |       01-roles.sh
|   |       02-schema.sql
|   |       03-catalogo.sql
|   |       04-permisos.sh
|   |       
|   \---seed
|           Dockerfile
|           requirements.txt
|           seed.py
|           
+---docs
|   +---decisiones
|   |       Decision_Autenticacion.md
|   |       Decision_Django_Flask.md
|   |       Decision_Generacion_De_Datos.md
|   |       
|   +---diagramas
|   |   +---base-de-datos
|   |   |       Base_de_Datos.md
|   |   |       Diagrama_Base_De_Datos.png
|   |   |       Diagrama_Base_De_Datos.puml
|   |   |       
|   |   +---despliegue
|   |   |       Diagrama_De_Despliegue.md
|   |   |       Diagrama_De_Despliegue.png
|   |   |       Diagrama_De_Despliegue.puml
|   |   |       
|   |   +---diagramas-componentes
|   |   |       Diagrama_De_Componentes.md
|   |   |       Diagrama_De_Componentes.png
|   |   |       Diagrama_de_Componentes.puml
|   |   |       
|   |   +---flujo-autenticacion
|   |   |       Diagrama_De_Autenticacion.md
|   |   |       Diagrama_De_Autenticacion.png
|   |   |       Diagrama_De_Autenticacion.puml
|   |   |       
|   |   \---maquina-estados
|   |           Maquina_de_Estados.md
|   |           
|   +---entrevistas
|   |       encuestados.md
|   |       muestras.md
|   |       preguntas.md
|   |       respuestas.md
|   |       
|   \---historias
|           HISTORIAS.md
|           
\---frontend
    |   .dockerignore
    |   Dockerfile
    |   index.html
    |   nginx.conf
    |   package-lock.json
    |   package.json
    |   vite.config.js
    |   
    \---src
        |   main.jsx
        |   
        +---componentes
        |       Aviso.jsx
        |       Boton.jsx
        |       Campo.jsx
        |       Cantidad.jsx
        |       Encabezado.jsx
        |       EstadoLocal.jsx
        |       Pagina.jsx
        |       Tarjeta.jsx
        |       
        +---configuracion
        |       avancesCocina.js
        |       columnasCocina.js
        |       estadosPedido.js
        |       opcionesFinanzas.js
        |       vistasPorRol.js
        |       
        +---contextos
        |       SesionContexto.jsx
        |       useCarrito.js
        |       
        +---estilos
        |   |   index.css
        |   |   
        |   +---base
        |   |       reset.css
        |   |       variables.css
        |   |       
        |   +---componentes
        |   |       aviso.css
        |   |       boton.css
        |   |       cantidad.css
        |   |       encabezado.css
        |   |       estadoLocal.css
        |   |       formulario.css
        |   |       pagina.css
        |   |       tarjeta.css
        |   |       
        |   \---paginas
        |           carrito.css
        |           cocina.css
        |           cuenta.css
        |           finanzas.css
        |           historial.css
        |           inicio.css
        |           login.css
        |           menu.css
        |           metricas.css
        |           pedido.css
        |           
        +---paginas
        |   +---carrito
        |   |       Carrito.jsx
        |   |       
        |   +---cocina
        |   |       DetallePedido.jsx
        |   |       Local.jsx
        |   |       PedidosCocina.jsx
        |   |       Platos.jsx
        |   |       Porciones.jsx
        |   |       
        |   +---cuenta
        |   |       MiCuenta.jsx
        |   |       
        |   +---finanzas
        |   |       HistorialGeneral.jsx
        |   |       
        |   +---historial
        |   |       MisPedidos.jsx
        |   |       
        |   +---inicio
        |   |       Inicio.jsx
        |   |       
        |   +---login
        |   |       Ingreso.jsx
        |   |       RetornoOauth.jsx
        |   |       
        |   +---menu
        |   |       Menu.jsx
        |   |       
        |   +---metricas
        |   |       Metricas.jsx
        |   |       
        |   +---pedido
        |   |       PedidoConfirmado.jsx
        |   |       
        |   \---registro
        |           CompletarPerfil.jsx
        |           Registro.jsx
        |           
        +---repositorios
        |       carritoRepositorio.js
        |       clienteHttp.js
        |       cocinaRepositorio.js
        |       cuentaRepositorio.js
        |       estadoRepositorio.js
        |       finanzasRepositorio.js
        |       historialRepositorio.js
        |       localRepositorio.js
        |       loginRepositorio.js
        |       menuRepositorio.js
        |       metricasRepositorio.js
        |       pedidoRepositorio.js
        |       platoRepositorio.js
        |       porcionRepositorio.js
        |       sesionRepositorio.js
        |       
        +---rutas
        |   |   AppRutas.jsx
        |   |   RutaProtegida.jsx
        |   |   
        |   \---modulos
        |           carritoRutas.jsx
        |           cocinaRutas.jsx
        |           cuentaRutas.jsx
        |           finanzasRutas.jsx
        |           historialRutas.jsx
        |           inicioRutas.jsx
        |           localRutas.jsx
        |           loginRutas.jsx
        |           menuRutas.jsx
        |           metricasRutas.jsx
        |           pedidoRutas.jsx
        |           platoRutas.jsx
        |           porcionRutas.jsx
        |           registroRutas.jsx
        |           
        +---servicios
        |       carritoServicio.js
        |       cocinaServicio.js
        |       cuentaServicio.js
        |       estadoServicio.js
        |       finanzasServicio.js
        |       historialServicio.js
        |       localServicio.js
        |       loginServicio.js
        |       menuServicio.js
        |       metricasServicio.js
        |       pedidoServicio.js
        |       platoServicio.js
        |       porcionServicio.js
        |       sesionServicio.js
        |       
        \---utilidades
                formatoPedido.js
                validaciones.js
                validacionesCuenta.js
                
