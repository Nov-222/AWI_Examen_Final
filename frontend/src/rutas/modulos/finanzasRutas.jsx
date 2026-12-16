import HistorialGeneral from "../../paginas/finanzas/HistorialGeneral.jsx";

export default [{ path: "/finanzas/historial", element: <HistorialGeneral />, protegida: true, roles: ["finanzas", "administrador"] }];
