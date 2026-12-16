import { useEffect, useRef, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Pagina from "../../componentes/Pagina.jsx";
import Tarjeta from "../../componentes/Tarjeta.jsx";

const MENSAJES = {
  "AUTH-01": "Tu cuenta está inactiva. Consulta con el administrador.",
  "AUTH-04": "No se pudo ingresar con ese proveedor. Verifica que tu correo esté verificado e intenta de nuevo.",
};

// Aqui vuelve el navegador desde Google o GitHub: canjea el codigo de un solo uso por la sesion.
export default function RetornoOauth() {
  const { canjearCodigo } = useSesion();
  const navegar = useNavigate();
  const [params] = useSearchParams();
  const [error, setError] = useState("");
  const yaCanjeado = useRef(false);

  useEffect(() => {
    if (yaCanjeado.current) return;
    yaCanjeado.current = true;

    const codigo = params.get("codigo");
    if (!codigo) {
      setError(MENSAJES[params.get("error")] ?? "No se pudo ingresar. Intenta de nuevo.");
      return;
    }
    canjearCodigo(codigo)
      .then(() => navegar("/", { replace: true }))
      .catch((e) => setError(e.message));
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <Pagina centrada>
      <Tarjeta>
        {error ? (
          <>
            <Aviso tipo="error">{error}</Aviso>
            <Boton to="/ingreso">Volver a intentar</Boton>
          </>
        ) : (
          <Aviso>Ingresando…</Aviso>
        )}
      </Tarjeta>
    </Pagina>
  );
}
