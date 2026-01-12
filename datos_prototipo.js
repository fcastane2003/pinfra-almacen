// DATOS REALES DEL SISTEMA ALMACEN PINFRA
// Extraido de la BD

const DATOS_SISTEMA = {
  "productos": [
    {
      "id": 1,
      "sku": "PROD-001",
      "nombre": "Aceite lustrador para madera atomizador",
      "stock": "2.50",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 2,
      "sku": "PROD-002",
      "nombre": "Aceite lustrador para madera botella",
      "stock": "5.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 3,
      "sku": "PROD-003",
      "nombre": "Ajax amonia (g)",
      "stock": "43.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 4,
      "sku": "PROD-004",
      "nombre": "Ajax polvo",
      "stock": "5.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 5,
      "sku": "PROD-005",
      "nombre": "Alcohol en gel galon 10 (g) (Mant)",
      "stock": "19.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 6,
      "sku": "PROD-006",
      "nombre": "Alcohol en gel galon 20 (g) (Mant)",
      "stock": "11.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 7,
      "sku": "PROD-007",
      "nombre": "Aspiradoras (Mant)",
      "stock": "4.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 8,
      "sku": "PROD-008",
      "nombre": "Bolsa Alta 50r 60x60",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 9,
      "sku": "PROD-009",
      "nombre": "Bolsa chica 20r 24x24",
      "stock": "11867.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 10,
      "sku": "PROD-010",
      "nombre": "Bolsa chica 30r 24x24",
      "stock": "750.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 11,
      "sku": "PROD-011",
      "nombre": "Bolsa mediana 10r",
      "stock": "250.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 12,
      "sku": "PROD-012",
      "nombre": "Bomba destapacaños",
      "stock": "6.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 13,
      "sku": "PROD-013",
      "nombre": "Bote de basura residuos peligrosos (Mant)",
      "stock": "7.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 14,
      "sku": "PROD-014",
      "nombre": "Botes de basura chicos",
      "stock": "93.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 15,
      "sku": "PROD-015",
      "nombre": "Botes de basura grandes",
      "stock": "7.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 16,
      "sku": "PROD-016",
      "nombre": "Cepillo pelo de camello (vidrios)",
      "stock": "3.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 17,
      "sku": "PROD-017",
      "nombre": "Escoba plástico Hechicera",
      "stock": "14.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 18,
      "sku": "PROD-018",
      "nombre": "Cloralex",
      "stock": "42.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 19,
      "sku": "PROD-019",
      "nombre": "Cubeta Verde",
      "stock": "3.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 20,
      "sku": "PROD-020",
      "nombre": "Detergente en Polvo",
      "stock": "1.00",
      "categoria": "<CategoriaProducto 1>"
    }
  ],
  "requisiciones": [
    {
      "id": 1,
      "numero": "REQ-1",
      "usuario": 1,
      "estado": "Entregada"
    },
    {
      "id": 2,
      "numero": "REQ-2",
      "usuario": 1,
      "estado": "Entregada"
    },
    {
      "id": 3,
      "numero": "REQ-3",
      "usuario": 1,
      "estado": "Entregada"
    },
    {
      "id": 4,
      "numero": "REQ-4",
      "usuario": 1,
      "estado": "Entregada"
    },
    {
      "id": 5,
      "numero": "REQ-5",
      "usuario": 1,
      "estado": "Entregada"
    },
    {
      "id": 6,
      "numero": "REQ-6",
      "usuario": 1,
      "estado": "Entregada"
    },
    {
      "id": 7,
      "numero": "REQ-7",
      "usuario": 1,
      "estado": "Entregada"
    },
    {
      "id": 8,
      "numero": "REQ-8",
      "usuario": 1,
      "estado": "Entregada"
    },
    {
      "id": 9,
      "numero": "REQ-9",
      "usuario": 1,
      "estado": "Entregada"
    },
    {
      "id": 10,
      "numero": "REQ-10",
      "usuario": 1,
      "estado": "Entregada"
    }
  ],
  "compras": [
    {
      "id": 1,
      "numero": "OC-1",
      "proveedor": 1,
      "estado": "Completada"
    },
    {
      "id": 2,
      "numero": "OC-2",
      "proveedor": 2,
      "estado": "Completada"
    },
    {
      "id": 3,
      "numero": "OC-3",
      "proveedor": 3,
      "estado": "Completada"
    },
    {
      "id": 4,
      "numero": "OC-4",
      "proveedor": 1,
      "estado": "Completada"
    },
    {
      "id": 5,
      "numero": "OC-5",
      "proveedor": 4,
      "estado": "Completada"
    },
    {
      "id": 6,
      "numero": "OC-6",
      "proveedor": 2,
      "estado": "Completada"
    },
    {
      "id": 7,
      "numero": "OC-7",
      "proveedor": 1,
      "estado": "Completada"
    },
    {
      "id": 8,
      "numero": "OC-8",
      "proveedor": 3,
      "estado": "Completada"
    },
    {
      "id": 9,
      "numero": "OC-9",
      "proveedor": 2,
      "estado": "Completada"
    },
    {
      "id": 10,
      "numero": "OC-10",
      "proveedor": 5,
      "estado": "Completada"
    }
  ],
  "usuarios": [
    {
      "id": 1,
      "nombre": "Administrator",
      "email": "admin@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 2,
      "nombre": "Cesar Carpio",
      "email": "cesar.carpio@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 3,
      "nombre": "Francisco Castañeda",
      "email": "francisco.castaneda@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 4,
      "nombre": "Belem Garibay",
      "email": "belem.garibay@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 5,
      "nombre": "Abel Rivera",
      "email": "abel.rivera@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 6,
      "nombre": "Lorenzo Cabrera",
      "email": "lorenzo.cabrera@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 7,
      "nombre": "Arcelia Castañeda",
      "email": "arcelia.castaneda@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 8,
      "nombre": "Armando Hernandez",
      "email": "armando.hernandez@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 9,
      "nombre": "Cristina Sánchez",
      "email": "cristina.sánchez@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 10,
      "nombre": "Patricia",
      "email": "patricia.patricia@pinfra.com.mx",
      "rol": "Usuario"
    }
  ]
};
