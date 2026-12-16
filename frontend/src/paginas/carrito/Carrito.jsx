import { useEffect, useState } from "react";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { useCarrito } from "../../contextos/useCarrito.js";
import { calcularTotal, horaPropuesta, limiteAlSumar, lineas } from "../../servicios/carritoServicio.js";
import { INTERVALO_MS, verMenuCompleto } from "../../servicios/menuServicio.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Cantidad from "../../componentes/Cantidad.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";
import Pagina from "../../componentes/Pagina.jsx";

export default function Carrito() {
  const { usuario, accessToken } = useSesion().sesion;
  const { carrito, unidades, cambiarCantidad, cambiar } = useCarrito(usuario.id);
  const [menu, setMenu] = useState(null);
  const [error, setError] = useState("");
  const [intento, setIntento] = useState(0);

  // Precios, porciones, estado del local y hora mínima se piden de nuevo cada pocos segundos.
  useEffect(() => {
    let vigente = true;
    let temporizador;
    const cargar = async () => {
      try {
        const datos = await verMenuCompleto(accessToken);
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
  }, [accessToken, intento]);

  const filas = menu ? lineas(carrito, menu.results) : [];
  const minima = menu?.hora_minima_recojo;
  const hora = carrito.hora || horaPropuesta(minima);
  const maximo = menu?.max_platos_pedido;

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <Pagina>
        <h1 className="carrito__titulo">Carrito</h1>
        <Boton to="/menu" variante="secundario">Volver al menú</Boton>

        {error && (
          <>
            <Aviso tipo="error">{error}</Aviso>
            <Boton type="button" onClick={() => setIntento((n) => n + 1)}>Reintentar</Boton>
          </>
        )}
        {!menu && !error && <p className="pagina__estado">Cargando…</p>}
        {menu && filas.length === 0 && <p className="pagina__estado">Tu carrito está vacío.</p>}

        {filas.length > 0 && (
          <>
            {!menu.local_abierto && (
              <Aviso tipo="error">El local está cerrado: por ahora no se puede pedir.</Aviso> // RN-13
            )}
            {maximo && unidades > maximo && (
              <Aviso tipo="error">El máximo por pedido es de {maximo} platos y llevas {unidades}.</Aviso> // RN-02
            )}

            <ul className="carrito__lista">
              {filas.map(({ plato, cantidad }) => (
                <li className="carrito__linea" key={plato.id}>
                  <div className="carrito__cabecera">
                    <span className="carrito__nombre">{plato.nombre}</span>
                    <span>Bs {calcularTotal([{ plato, cantidad }])}</span>
                  </div>
                  <Cantidad nombre={plato.nombre} valor={cantidad} puedeSumar={plato.se_puede_agregar && !limiteAlSumar(carrito, plato, maximo)} // RN-02
                    alCambiar={(n) => cambiarCantidad(plato.id, n)} />
                  {plato.se_puede_agregar && limiteAlSumar(carrito, plato, maximo) && (
                    <p role="status">{limiteAlSumar(carrito, plato, maximo)}</p>
                  )}
                  {!plato.habilitado && (
                    <Aviso tipo="error">Ya no está disponible. Quítalo del carrito.</Aviso> // RN-04
                  )}
                  {plato.habilitado && menu.local_abierto && cantidad > plato.porciones_disponibles && (
                    <Aviso tipo="error">Solo quedan {plato.porciones_disponibles} porciones.</Aviso>
                  )}
                </li>
              ))}
            </ul>

            <p className="carrito__total">Total: Bs {calcularTotal(filas)}</p>

            <label className="carrito__etiqueta" htmlFor="modificaciones">Modificaciones (opcional)</label>
            <textarea id="modificaciones" className="carrito__campo" rows="3" maxLength="300"
              placeholder="Ej.: sin cebolla en el pique" value={carrito.modificaciones} // RN-01
              onChange={(e) => cambiar({ modificaciones: e.target.value })} />

            {minima ? (
              <>
                <label className="carrito__etiqueta" htmlFor="hora">Hora de recojo (hoy)</label>
                <input id="hora" type="time" className="carrito__campo" min={minima} value={hora}
                  onChange={(e) => cambiar({ hora: e.target.value })} />
                {hora < minima && (
                  <Aviso tipo="error">La hora de recojo más temprana es {minima}.</Aviso> // RN-05
                )}
              </>
            ) : (
              <Aviso tipo="error">Ya no queda una hora de recojo disponible para hoy.</Aviso> // RN-05
            )}
          </>
        )}
      </Pagina>
    </>
  );
}
