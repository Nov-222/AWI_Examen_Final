# Diagrama de despliegue

![Diagrama de despliegue](Diagrama_De_Despliegue.png)

El código del diagrama está en [Diagrama_De_Despliegue.puml](Diagrama_De_Despliegue.puml).

El sistema se despliega en una instancia **AWS EC2** con Docker Compose.

## Direcciones

| Dirección | Destino |
|---|---|
| `elcortijo.chickenkiller.com` | React: aplicación |
| `elcortijoadmin.chickenkiller.com` | React: administración |
| `elcortijodjango.chickenkiller.com` | Django |
| `elcortijoflask.chickenkiller.com` | Flask |

Los subdominios se administran en FreeDNS y apuntan a la IP elástica de la instancia.

## Contenedores

| Contenedor | Función | Puerto |
|---|---|---|
| Nginx | Única entrada; atiende HTTPS y reparte las peticiones según el subdominio | 80 y 443, públicos |
| React | Entrega los archivos compilados de la interfaz | Interno |
| Django | Operación del negocio | 8000, interno |
| Flask | Análisis | 5000, interno |
| PostgreSQL | Base de datos | 5432, interno |

El puerto 80 solo redirige a HTTPS.

## Volúmenes

- **Datos:** conserva la base de datos al apagar la instancia.
- **Certificados:** conserva el certificado de Let's Encrypt, para no pedirlo en cada sesión.

## Decisiones

- **Nginx como única entrada:** el certificado se configura en un solo lugar y los demás
  servicios no quedan expuestos.
- **Base de datos sin acceso público:** solo Django y Flask se conectan a ella.

## Limitación

El servidor solo puede permanecer encendido durante 3 horas por sesión.