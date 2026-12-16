import { useEffect, useState } from "react";
import { useCarrito } from "../../contextos/useCarrito.js";
import { limiteAlSumar } from "../../servicios/carritoServicio.js";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { INTERVALO_MS, TAMANO_PAGINA, verMenu } from "../../servicios/menuServicio.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Cantidad from "../../componentes/Cantidad.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";
import Pagina from "../../componentes/Pagina.jsx";

function estadoDe(plato, localAbierto) {
  if (!plato.habilitado) return "No disponible"; // RN-04
  if (!localAbierto) return ""; // RN-13
  if (plato.porciones_disponibles <= 0) return "Agotado";
  return `Quedan ${plato.porciones_disponibles} porciones`;
}

export default function Menu() {
  const { usuario, accessToken } = useSesion().sesion;
  const [filtro, setFiltro] = useState({ nombre: "", orden: "nombre", pagina: 1 });
  const [menu, setMenu] = useState(null);
  const [error, setError] = useState("");
  const [intento, setIntento] = useState(0);
  const { carrito, unidades, cambiarCantidad } = useCarrito(usuario.id);

  useEffect(() => {
    let vigente = true; // si el filtro cambia, se ignora la respuesta anterior (CC-2)
    let temporizador;
    const cargar = async () => {
      try {
        const datos = await verMenu(filtro, accessToken);
        if (!vigente) return;
        setMenu(datos);
        setError("");
      } catch (e) {
        if (vigente) setError(e.message);
      }
      if (vigente) temporizador = setTimeout(cargar, INTERVALO_MS);
    };
    cargar();
    return () => {
      vigente = false;
      clearTimeout(temporizador);
    };
  }, [filtro, accessToken, intento]);

  const cambiar = (cambios) => setFiltro((actual) => ({ ...actual, pagina: 1, ...cambios }));
  const paginas = menu ? Math.max(Math.ceil(menu.count / TAMANO_PAGINA), 1) : 1;

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <Pagina>
        <h1 className="menu__titulo">Menú</h1>
        <Boton to="/carrito" variante="secundario">Ver carrito ({unidades})</Boton>

        <div className="menu__filtros">
          <input className="menu__campo" type="search" aria-label="Buscar plato" placeholder="Buscar plato"
            value={filtro.nombre} onChange={(e) => cambiar({ nombre: e.target.value })} />
          <select className="menu__campo" aria-label="Ordenar" value={filtro.orden}
            onChange={(e) => cambiar({ orden: e.target.value })}>
            <option value="nombre">Nombre (A-Z)</option>
            <option value="precio">Precio: menor a mayor</option>
            <option value="-precio">Precio: mayor a menor</option>
          </select>
        </div>

        {error && (
          <>
            <Aviso tipo="error">{error}</Aviso>
            <Boton type="button" onClick={() => setIntento((n) => n + 1)}>Reintentar</Boton>
          </>
        )}
        {!menu && !error && <p className="pagina__estado">Cargando…</p>}
        {menu && !menu.local_abierto && (
          <Aviso>El local está cerrado. Puedes ver los platos, pero no hacer pedidos.</Aviso> // RN-13
        )}
        {menu && menu.results.length === 0 && <p className="pagina__estado">No hay platos para mostrar.</p>}

        {menu && (
          <ul className="menu__lista">
            {menu.results.map((plato) => (
              <li className={`menu__plato ${plato.habilitado ? "" : "menu__plato--apagado"}`} key={plato.id}>
                <div className="menu__cabecera">
                  <h2 className="menu__nombre">{plato.nombre}</h2>
                  <span className="menu__precio">Bs {plato.precio}</span>
                </div>
                <p className="menu__descripcion">{plato.descripcion}</p>
                <p className="menu__estado">{estadoDe(plato, menu.local_abierto)}</p>
                {(plato.se_puede_agregar || carrito.platos[plato.id] > 0) && (
                  <Cantidad nombre={plato.nombre} valor={carrito.platos[plato.id] ?? 0}
                    puedeSumar={plato.se_puede_agregar && !limiteAlSumar(carrito, plato, menu.max_platos_pedido)} // RN-02, RN-04, RN-13
                    alCambiar={(n) => cambiarCantidad(plato.id, n)} />
                )}
                {carrito.platos[plato.id] > 0 && limiteAlSumar(carrito, plato, menu.max_platos_pedido) && (
                  <p className="menu__descripcion" role="status">{limiteAlSumar(carrito, plato, menu.max_platos_pedido)}</p>
                )}
              </li>
            ))}
          </ul>
        )}

        {paginas > 1 && (
          <nav className="menu__paginas" aria-label="Páginas">
            <Boton type="button" variante="secundario" disabled={filtro.pagina <= 1}
              onClick={() => cambiar({ pagina: filtro.pagina - 1 })}>Anterior</Boton>
            <span>{filtro.pagina} / {paginas}</span>
            <Boton type="button" variante="secundario" disabled={filtro.pagina >= paginas}
              onClick={() => cambiar({ pagina: filtro.pagina + 1 })}>Siguiente</Boton>
          </nav>
        )}
      </Pagina>
    </>
  );
}
