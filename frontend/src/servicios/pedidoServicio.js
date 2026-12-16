import * as pedidoRepositorio from "../repositorios/pedidoRepositorio.js";

// Arma lo que se envía al servidor. El servidor decide si el pedido se acepta (RN-01, 02, 04, 05, 13 y 14).
export const armarPedido = (carrito, hora) => ({
  platos: Object.entries(carrito.platos)
    .filter(([, cantidad]) => cantidad > 0)
    .map(([id, cantidad]) => ({ plato_id: Number(id), cantidad })),
  modificaciones: carrito.modificaciones.trim(),
  hora_recojo: hora,
});

export const comprar = (carrito, hora, token) => pedidoRepositorio.crear(armarPedido(carrito, hora), token);
