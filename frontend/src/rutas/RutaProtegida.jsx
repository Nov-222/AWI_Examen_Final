import { Navigate } from "react-router-dom";
import { Navigate, useLocation } from "react-router-dom";
import { useSesion } from "../contextos/SesionContexto.jsx";

const RUTA_PERFIL = "/completar-perfil";

// Sin sesion lleva al ingreso. Con `roles`, solo entra quien tenga alguno de ellos.
// Ocultar una vista no es autorizacion: cada endpoint vuelve a validar el rol.
export default function RutaProtegida({ roles, children }) {
  const { sesion, cargando } = useSesion();
  const { pathname } = useLocation();
  if (cargando) return <p className="pagina__estado">Cargando…</p>;
  if (!sesion) return <Navigate to="/ingreso" replace />;
  const { usuario } = sesion;
  // Un cliente sin telefono completa su perfil antes de usar el sistema (HU-02). El servidor tambien lo exige.
  if (usuario.roles.includes("cliente") && !usuario.perfil_completo && pathname !== RUTA_PERFIL) {
    return <Navigate to={RUTA_PERFIL} replace />;
  }
  if (roles && !roles.some((r) => sesion.usuario.roles.includes(r))) return <Navigate to="/" replace />;
  return children;
}
