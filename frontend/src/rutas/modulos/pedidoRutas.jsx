import PedidoConfirmado from "../../paginas/pedido/PedidoConfirmado.jsx";

export default [{ path: "/pedido-confirmado", element: <PedidoConfirmado />, protegida: true, roles: ["cliente"] }];
