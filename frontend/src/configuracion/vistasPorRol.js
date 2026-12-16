// Vistas de cada rol (ARTEFACTO.md, seccion 7). Cada HU convierte las suyas en { titulo, ruta }.
export const ROLES = [
  { id: "cliente", titulo: "Cliente", vistas: [{ titulo: "Menú", ruta: "/menu" }, { titulo: "Carrito", ruta: "/carrito" }, { titulo: "Mis pedidos", ruta: "/mis-pedidos" }] },
  { id: "cocina", titulo: "Cocina", vistas: [{ titulo: "Pedidos", ruta: "/cocina/pedidos" }, { titulo: "Local", ruta: "/cocina/local" }, { titulo: "Platos", ruta: "/cocina/platos" }, { titulo: "Porciones del día", ruta: "/cocina/porciones" }] },
  { id: "finanzas", titulo: "Finanzas", vistas: [{ titulo: "Historial general", ruta: "/finanzas/historial" }, "Última jornada"] },
  { id: "administrador", titulo: "Administración", vistas: ["Usuarios y roles", "Menú y configuración", { titulo: "Métricas", ruta: "/metricas" }, "Reembolsos", "Auditoría"] },
];

