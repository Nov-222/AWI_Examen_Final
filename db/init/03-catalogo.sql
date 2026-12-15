-- Datos fijos del sistema: se cargan siempre, tambien en produccion.

INSERT INTO rol (nombre) VALUES ('cliente'), ('cocina'), ('finanzas'), ('administrador');

INSERT INTO plato (nombre, descripcion, precio) VALUES
    ('Fricase',
     'Guiso de carne de cerdo con ají amarillo, servido con mote y chuño.', 40.00),
    ('Rinon al Jugo',
     'Riñón guisado en su jugo con cebolla y condimentos, acompañado de arroz y papa.', 40.00),
    ('Chicharron de Chancho',
     'Trozos de cerdo fritos y dorados, con mote, papa y llajwa.', 55.00),
    ('Pique Macho',
     'Trozos de carne y salchicha con papas fritas, cebolla, tomate, locoto y huevo cocido.', 50.00),
    ('Picante de Pollo',
     'Pollo en salsa picante de ají, acompañado de papa y arroz.', 45.00),
    ('Keperi',
     'Plato típico del Beni: carne de res guisada con pimentón y ají.', 50.00),
    ('Milanesa de Pollo',
     'Pechuga de pollo apanada y frita, con arroz, papas fritas y ensalada.', 40.00),
    ('Sopa de Mani',
     'Sopa espesa de maní con carne, fideo y papas fritas.', 30.00);

-- Una sola fila. El maximo de platos por pedido es un valor inicial: el administrador lo cambia (HU-17).
INSERT INTO configuracion (id, local_abierto, max_platos_pedido) VALUES (1, false, 10);