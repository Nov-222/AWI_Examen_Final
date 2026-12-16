import { Navigate } from "react-router-dom";
import { useSesion } from "../contextos/SesionContexto.jsx";

// Sin sesion lleva al ingreso. Con `roles`, solo entra quien tenga alguno de ellos.
// Ocultar una vista no es autorizacion: cada endpoint vuelve a validar el rol.
export default function RutaProtegida({ roles, children }) {
  const { sesion, cargando } = useSesion();
  if (cargando) return <p className="pagina__estado">Cargando…</p>;
  if (!sesion) return <Navigate to="/ingreso" replace />;
  if (roles && !roles.some((r) => sesion.usuario.roles.includes(r))) return <Navigate to="/" replace />;
  return children;
}
