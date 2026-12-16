import { Navigate, useLocation } from "react-router-dom";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import Boton from "../../componentes/Boton.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";
import Pagina from "../../componentes/Pagina.jsx";

// Pantalla provisional de HU-06. Cuando exista el historial (HU-07), el cliente irá allí al terminar la compra.
// El pedido llega por el estado de la navegación: si se recarga la página, se vuelve al menú.
export default function PedidoConfirmado() {
  const { usuario } = useSesion().sesion;
  const pedido = useLocation().state?.pedido;
  if (!pedido) return <Navigate to="/menu" replace />;

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <Pagina>
        <h1 className="pedido__titulo">Pedido confirmado</h1>
        <p className="pedido__estado" role="status">
          Tu pedido n.º {pedido.id} está pendiente y pagado con QR (simulado).
        </p>

        <ul className="pedido__lista">
          {pedido.platos.map((linea) => (
            <li className="pedido__linea" key={linea.plato_id}>
              <span>{linea.cantidad} × {linea.nombre}</span>
              <span>Bs {linea.subtotal}</span>
            </li>
          ))}
        </ul>

        <p className="pedido__total">Total: Bs {pedido.total}</p>
        <p>Hora de recojo: {pedido.hora_recojo}</p>
        {pedido.modificaciones && <p>Modificaciones: {pedido.modificaciones}</p>}

        <Boton to="/menu">Volver al menú</Boton>
      </Pagina>
    </>
  );
}
