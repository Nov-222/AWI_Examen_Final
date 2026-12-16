"""Carga de datos de volumen para El Cortijo.

Reproducible: misma semilla, mismas fechas y mismo resultado. Se puede ejecutar
cuantas veces haga falta: vacia las tablas de volumen y las vuelve a cargar.
Las tablas fijas (rol, plato, configuracion) no se tocan: vienen de db/init/03-catalogo.sql.

Orden de generacion (para que los datos sean coherentes entre si):
  usuarios -> pedidos y detalle -> auditoria -> disponibilidad diaria (derivada de los pedidos).
"""
import base64
import datetime as dt
import hashlib
import io
import os
import random

import psycopg2

SEMILLA = 42
N_CLIENTES = 100_000
N_PEDIDOS = 100_000
PROPORCION_OAUTH = 0.30            # clientes con cuenta de Google o GitHub vinculada
INICIO = dt.date(2023, 12, 16)     # 3 anios de operacion simulada
FIN = dt.date(2026, 12, 14)
LA_PAZ_A_UTC = dt.timedelta(hours=4)   # America/La_Paz es UTC-4 todo el anio

NOMBRES = ["Maria", "Juan", "Carlos", "Ana", "Luis", "Rosa", "Jorge", "Carmen", "Pedro", "Lucia",
           "Miguel", "Elena", "Diego", "Sofia", "Raul", "Patricia", "Daniel", "Gabriela", "Mario", "Silvia"]
APELLIDOS = ["Mamani", "Quispe", "Flores", "Condori", "Choque", "Rojas", "Gutierrez", "Vargas", "Mendoza",
             "Torrez", "Callisaya", "Villca", "Rios", "Cruz", "Salazar", "Aguilar", "Fernandez", "Lopez"]
MODIFICACIONES = ["Sin aji", "Poco picante", "Sin cebolla", "Arroz extra", "Sin papa", "Con mas salsa"]
MOTIVOS_REEMBOLSO = ["Plato en mal estado", "Pedido incompleto", "Error en el cobro", "Demora excesiva"]


def hash_django(clave: str) -> str:
    """Formato pbkdf2_sha256 de Django. Se calcula una vez y se reutiliza (calcular 100 000 seria lento)."""
    sal, iteraciones = "elcortijo", 720_000
    h = hashlib.pbkdf2_hmac("sha256", clave.encode(), sal.encode(), iteraciones)
    return f"pbkdf2_sha256${iteraciones}${sal}${base64.b64encode(h).decode().strip()}"


def ts(momento: dt.datetime) -> str:
    return momento.strftime("%Y-%m-%d %H:%M:%S+00")


def copiar(cur, tabla, columnas, filas):
    buf = io.StringIO()
    for fila in filas:
        buf.write("\t".join("\\N" if v is None else str(v) for v in fila) + "\n")
    buf.seek(0)
    cur.copy_expert(f"COPY {tabla} ({', '.join(columnas)}) FROM STDIN", buf)
    print(f"  {tabla}: {cur.rowcount} filas")


def main():
    rng = random.Random(SEMILLA)
    conn = psycopg2.connect(
        host=os.environ.get("DB_HOST", "db"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )
    cur = conn.cursor()
    clave_hash = hash_django(os.environ.get("SEED_PASSWORD", "cambiar"))

    cur.execute("SELECT id, nombre FROM rol")
    rol = {n: i for i, n in cur.fetchall()}
    cur.execute("SELECT id, precio FROM plato ORDER BY id")
    platos = cur.fetchall()                       # [(id, precio), ...]
    cur.execute("SELECT max_platos_pedido FROM configuracion WHERE id = 1")
    max_platos = cur.fetchone()[0]

    cur.execute("SELECT count(*) FROM pedido")
    if cur.fetchone()[0] > 0 and os.environ.get("SEED_FORZAR") != "1":
        print("La base ya tiene datos: no se carga nada. Para recargar: SEED_FORZAR=1")
        conn.close()
        return

    print("Vaciando tablas de volumen...")
    cur.execute("TRUNCATE codigo_oauth, token_refresco, auditoria, detalle_pedido, pedido, "
                "disponibilidad_diaria, identidad, usuario_rol, usuario RESTART IDENTITY")

    # ---------------- usuarios ----------------
    print("Usuarios...")
    personal = [  # (nombre, ap. paterno, ap. materno, correo, roles)
        ("Nancy Pamela", "Lara", "Pradel", "nancy@elcortijo.test",
         ["administrador", "cocina", "finanzas", "cliente"]),
        ("Veronica", "Lara", "Pradel", "veronica@elcortijo.test", ["cocina"]),
        ("Aaron", "Cuellar", "Lara", "aaron@elcortijo.test", ["cocina"]),
        ("Finanzas", "Prueba", None, "finanzas@elcortijo.test", ["finanzas"]),   # solo finanzas, para probar 403
    ]
    ID_ADMIN, IDS_COCINA = 1, [2, 3]
    usuarios, usuario_rol = [], []
    for uid, (nom, ap, am, mail, roles) in enumerate(personal, 1):
        usuarios.append((uid, nom, ap, am, mail, "70000000", None, clave_hash, "f", "t"))
        usuario_rol += [(uid, rol[r]) for r in roles]
    primer_cliente = len(personal) + 1
    clientes = list(range(primer_cliente, primer_cliente + N_CLIENTES))
    for uid in clientes:
        n = uid - primer_cliente + 1
        usuarios.append((uid, rng.choice(NOMBRES), rng.choice(APELLIDOS), rng.choice(APELLIDOS),
                         f"cliente{n}@example.com", f"7{rng.randrange(1_000_000, 10_000_000)}",
                         None, clave_hash, "f", "t"))
        usuario_rol.append((uid, rol["cliente"]))
    copiar(cur, "usuario", ["id", "nombre", "apellido_paterno", "apellido_materno", "email", "telefono",
                            "nit", "password_hash", "es_habitual", "activo"], usuarios)
    copiar(cur, "usuario_rol", ["usuario_id", "rol_id"], usuario_rol)

    identidades = []
    for uid in clientes:
        if rng.random() < PROPORCION_OAUTH:
            proveedor = "google" if rng.random() < 0.7 else "github"
            identidades.append((len(identidades) + 1, uid, proveedor, f"{proveedor}-{uid}"))
    copiar(cur, "identidad", ["id", "usuario_id", "proveedor", "id_proveedor"], identidades)

    # ---------------- pedidos, detalle y auditoria ----------------
    print("Pedidos, detalle y auditoria...")
    dias = (FIN - INICIO).days + 1
    fechas = sorted(INICIO + dt.timedelta(days=rng.randrange(dias)) for _ in range(N_PEDIDOS))
    pedidos, detalles, aud = [], [], []
    reservadas = {}                                # (fecha, plato_id) -> porciones pedidas
    for pid, fecha in enumerate(fechas, 1):
        local = dt.datetime.combine(fecha, dt.time(10, 0)) + dt.timedelta(seconds=rng.randrange(4 * 3600))
        creado = local + LA_PAZ_A_UTC
        recojo = creado + dt.timedelta(minutes=rng.randint(30, 120))   # cumple RN-05

        elegidos = rng.sample(platos, rng.choices([1, 2, 3], [50, 35, 15])[0])
        total = 0
        for plato_id, precio in elegidos:
            cantidad = rng.choices([1, 2, 3], [60, 30, 10])[0]
            detalles.append((len(detalles) + 1, pid, plato_id, cantidad, precio))
            reservadas[(fecha, plato_id)] = reservadas.get((fecha, plato_id), 0) + cantidad
            total += cantidad * int(precio)
        assert sum(d[3] for d in detalles[-len(elegidos):]) <= max_platos

        r = rng.random()
        estado = "recogido" if r < 0.90 else "no_recogido" if r < 0.96 else "reembolsado"

        cocina = rng.choice(IDS_COCINA)
        t1 = creado + dt.timedelta(minutes=rng.randint(2, 10))
        t2 = t1 + dt.timedelta(minutes=rng.randint(10, 25))
        aud.append((cocina, pid, "cambio_estado", "pendiente->en_preparacion", None, t1))
        aud.append((cocina, pid, "cambio_estado", "en_preparacion->preparado", None, t2))
        if estado == "no_recogido":
            t3 = dt.datetime.combine(fecha, dt.time(15, 0)) + LA_PAZ_A_UTC      # al cerrar el local
            aud.append((cocina, pid, "cambio_estado", "preparado->no_recogido", None, t3))
            salida = None
        else:
            t3 = max(recojo, t2) + dt.timedelta(minutes=rng.randint(0, 15))
            aud.append((cocina, pid, "cambio_estado", "preparado->recogido", None, t3))
            salida = t3
        if estado == "reembolsado":
            aud.append((ID_ADMIN, pid, "reembolso_total", rng.choice(MOTIVOS_REEMBOLSO), total,
                        t3 + dt.timedelta(minutes=rng.randint(30, 1440))))
        elif estado == "recogido" and total >= 10 and rng.random() < 0.02:
            aud.append((ID_ADMIN, pid, "reembolso_parcial", rng.choice(MOTIVOS_REEMBOLSO),
                        rng.randint(5, total - 1), t3 + dt.timedelta(minutes=rng.randint(30, 1440))))

        pedidos.append((pid, rng.choice(clientes), estado, ts(creado), ts(recojo),
                        None if salida is None else ts(salida),
                        rng.choice(MODIFICACIONES) if rng.random() < 0.15 else None, "qr", "t"))

    for fecha in (INICIO + dt.timedelta(days=i) for i in range(dias)):    # abrir y cerrar el local cada dia
        aud.append((rng.choice(IDS_COCINA), None, "abrir_local", None, None,
                    dt.datetime.combine(fecha, dt.time(9, 30)) + LA_PAZ_A_UTC))
        aud.append((rng.choice(IDS_COCINA), None, "cerrar_local", None, None,
                    dt.datetime.combine(fecha, dt.time(15, 0)) + LA_PAZ_A_UTC))

    aud.sort(key=lambda a: a[5])
    aud = [(i, a[0], a[1], a[2], a[3], a[4], ts(a[5])) for i, a in enumerate(aud, 1)]

    copiar(cur, "pedido", ["id", "cliente_id", "estado", "creado_en", "hora_recojo", "hora_salida",
                           "modificaciones", "metodo_pago", "pagado"], pedidos)
    copiar(cur, "detalle_pedido", ["id", "pedido_id", "plato_id", "cantidad", "precio_unitario"], detalles)
    copiar(cur, "auditoria", ["id", "usuario_id", "pedido_id", "accion", "motivo", "monto", "fecha"], aud)

    # ---------------- disponibilidad diaria (derivada de los pedidos) ----------------
    print("Disponibilidad diaria...")
    disp = []
    for i in range(dias):
        fecha = INICIO + dt.timedelta(days=i)
        for plato_id, _ in platos:
            res = reservadas.get((fecha, plato_id), 0)
            disp.append((len(disp) + 1, plato_id, fecha, res + rng.randint(0, 10), res))
    copiar(cur, "disponibilidad_diaria",
           ["id", "plato_id", "fecha", "porciones_totales", "porciones_reservadas"], disp)

    for tabla in ["usuario", "identidad", "disponibilidad_diaria", "pedido", "detalle_pedido", "auditoria"]:
        cur.execute(f"SELECT setval(pg_get_serial_sequence('{tabla}', 'id'), (SELECT max(id) FROM {tabla}))")
    conn.commit()

    # ---------------- verificacion ----------------
    print("Verificando coherencia...")
    cur.execute("""
        WITH v AS (
            SELECT dp.plato_id, (p.creado_en AT TIME ZONE 'America/La_Paz')::date AS fecha, sum(dp.cantidad) AS c
            FROM detalle_pedido dp JOIN pedido p ON p.id = dp.pedido_id GROUP BY 1, 2)
        SELECT count(*) FROM disponibilidad_diaria d
        LEFT JOIN v USING (plato_id, fecha) WHERE d.porciones_reservadas <> coalesce(v.c, 0)""")
    assert cur.fetchone()[0] == 0, "porciones_reservadas no coincide con los pedidos"
    cur.execute("SELECT count(*) FROM pedido p WHERE NOT EXISTS (SELECT 1 FROM detalle_pedido d WHERE d.pedido_id = p.id)")
    assert cur.fetchone()[0] == 0, "hay pedidos sin detalle"
    for tabla in ["rol", "usuario", "usuario_rol", "identidad", "plato", "disponibilidad_diaria",
                  "pedido", "detalle_pedido", "auditoria", "configuracion"]:
        cur.execute(f"SELECT count(*) FROM {tabla}")
        print(f"  {tabla:<22}{cur.fetchone()[0]:>10}")
    conn.close()
    print("Listo. Cuentas de prueba (clave: SEED_PASSWORD):")
    print("  administrador  nancy@elcortijo.test   (tambien cocina, finanzas y cliente)")
    print("  cocina         veronica@elcortijo.test, aaron@elcortijo.test")
    print("  finanzas       finanzas@elcortijo.test")
    print("  cliente        cliente1@example.com ... cliente100000@example.com")


if __name__ == "__main__":
    main()