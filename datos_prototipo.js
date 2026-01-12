// DATOS REALES DEL SISTEMA ALMACEN PINFRA
// Extraído de la BD con corte al 29/12/2025
// Requisiciones del 07/01/2026 EXCLUIDAS
// Incluye evidencias de órdenes de compra

const DATOS_SISTEMA = {
  "productos": [
    {
      "id": 1,
      "sku": "PROD-001",
      "nombre": "Aceite lustrador para madera atomizador",
      "stock": "5.00",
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
      "stock": "13867.00",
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
      "stock": "17.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 18,
      "sku": "PROD-018",
      "nombre": "Cloralex",
      "stock": "54.00",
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
    },
    {
      "id": 21,
      "sku": "PROD-021",
      "nombre": "Disco Bonet Blanco",
      "stock": "1.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 22,
      "sku": "PROD-022",
      "nombre": "Disco Bonet Canela",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 23,
      "sku": "PROD-023",
      "nombre": "Disco Bonet Negro",
      "stock": "3.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 24,
      "sku": "PROD-024",
      "nombre": "Disco Bonet Verde",
      "stock": "9.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 25,
      "sku": "PROD-025",
      "nombre": "Easy off",
      "stock": "4.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 26,
      "sku": "PROD-026",
      "nombre": "Escoba de mijo",
      "stock": "20.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 27,
      "sku": "PROD-027",
      "nombre": "Escoba plastico grande",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 28,
      "sku": "PROD-028",
      "nombre": "Fabuloso",
      "stock": "41.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 29,
      "sku": "PROD-029",
      "nombre": "Fibra Blanca",
      "stock": "95.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 30,
      "sku": "PROD-030",
      "nombre": "Fibra Negra",
      "stock": "95.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 31,
      "sku": "PROD-031",
      "nombre": "Fibra Verde",
      "stock": "80.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 32,
      "sku": "PROD-032",
      "nombre": "Franela Blanca",
      "stock": "60.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 33,
      "sku": "PROD-033",
      "nombre": "Guantes Amarillo 7",
      "stock": "59.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 34,
      "sku": "PROD-034",
      "nombre": "Guantes Amarillo 8",
      "stock": "40.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 35,
      "sku": "PROD-035",
      "nombre": "Guantes de nitrilo (Mant)",
      "stock": "66.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 36,
      "sku": "PROD-036",
      "nombre": "Guantes Rojo 7",
      "stock": "8.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 37,
      "sku": "PROD-037",
      "nombre": "Guantes Rojo 8",
      "stock": "13.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 38,
      "sku": "PROD-038",
      "nombre": "Hipoclorito al 10%",
      "stock": "72.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 39,
      "sku": "PROD-039",
      "nombre": "Hipoclorito al 13% (Mant)",
      "stock": "20.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 40,
      "sku": "PROD-040",
      "nombre": "Jabon con cloro (g)",
      "stock": "43.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 41,
      "sku": "PROD-041",
      "nombre": "Jabon industrial (Mant)",
      "stock": "19.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 42,
      "sku": "PROD-042",
      "nombre": "Jabon para Alfombras 10 kg Polvo",
      "stock": "3.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 43,
      "sku": "PROD-043",
      "nombre": "Jabon para trastes (g)",
      "stock": "30.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 44,
      "sku": "PROD-044",
      "nombre": "Jalador para Piso",
      "stock": "6.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 45,
      "sku": "PROD-045",
      "nombre": "Jalador para vidrios",
      "stock": "4.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 46,
      "sku": "PROD-046",
      "nombre": "Limpia vidrios (g)",
      "stock": "30.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 47,
      "sku": "PROD-047",
      "nombre": "Limpiador multiusos (fabuloso g)",
      "stock": "4.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 48,
      "sku": "PROD-048",
      "nombre": "Limpiador p/acero inoxidable",
      "stock": "1.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 49,
      "sku": "PROD-049",
      "nombre": "Limpiador para madera - Pledge",
      "stock": "16.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 50,
      "sku": "PROD-050",
      "nombre": "Limpiador para piso de madera - Bruce",
      "stock": "2.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 51,
      "sku": "PROD-051",
      "nombre": "Limpiador para piso de madera - DU CHATEAU",
      "stock": "2.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 52,
      "sku": "PROD-052",
      "nombre": "Limpiador para pisos de madera - Alex",
      "stock": "13.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 53,
      "sku": "PROD-053",
      "nombre": "Limpiador para serpentines (Mant)",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 54,
      "sku": "PROD-054",
      "nombre": "Masetas de mimbre (Mant)",
      "stock": "7.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 55,
      "sku": "PROD-055",
      "nombre": "Masetas de plastico color café (Mant)",
      "stock": "10.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 56,
      "sku": "PROD-056",
      "nombre": "Mechudo",
      "stock": "20.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 57,
      "sku": "PROD-057",
      "nombre": "Mechudo rojo",
      "stock": "4.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 58,
      "sku": "PROD-058",
      "nombre": "Micro Fibra Amarilla",
      "stock": "50.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 59,
      "sku": "PROD-059",
      "nombre": "Micro Fibra Amarilla (ch)",
      "stock": "5.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 60,
      "sku": "PROD-060",
      "nombre": "Micro Fibra Azul",
      "stock": "43.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 61,
      "sku": "PROD-061",
      "nombre": "Micro Fibra Blanca",
      "stock": "3.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 62,
      "sku": "PROD-062",
      "nombre": "Micro Fibra Gris",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 63,
      "sku": "PROD-063",
      "nombre": "Micro Fibra Verde",
      "stock": "34.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 64,
      "sku": "PROD-064",
      "nombre": "Mop",
      "stock": "2.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 65,
      "sku": "PROD-065",
      "nombre": "Papel Higienico (Rollo) Dalia",
      "stock": "297.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 66,
      "sku": "PROD-066",
      "nombre": "Papel Higienico Petalo (colchón)",
      "stock": "390.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 67,
      "sku": "PROD-067",
      "nombre": "Pastillas media luna sanitisantes",
      "stock": "142.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 68,
      "sku": "PROD-068",
      "nombre": "Pino del Bosque",
      "stock": "4.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 69,
      "sku": "PROD-069",
      "nombre": "Pinol",
      "stock": "39.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 70,
      "sku": "PROD-070",
      "nombre": "Recojedor metalico",
      "stock": "7.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 71,
      "sku": "PROD-071",
      "nombre": "Sanitizante (Mant)",
      "stock": "65.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 72,
      "sku": "PROD-072",
      "nombre": "Shampoo  para manos (g)",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 73,
      "sku": "PROD-073",
      "nombre": "Tapete anti salpicadura",
      "stock": "42.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 74,
      "sku": "PROD-074",
      "nombre": "Toalla (Rollo) PETALO",
      "stock": "250.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 75,
      "sku": "PROD-075",
      "nombre": "Bolsa Alta 50r 60x60",
      "stock": "2544.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 76,
      "sku": "PROD-076",
      "nombre": "Jabón Líquido para manos Rojo (g)",
      "stock": "50.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 77,
      "sku": "PROD-077",
      "nombre": "Fabuloso Concentrado (g)",
      "stock": "53.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 78,
      "sku": "PROD-078",
      "nombre": "Guantes Amarillo 9",
      "stock": "13.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 79,
      "sku": "PROD-079",
      "nombre": "Jerga Carpe",
      "stock": "65.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 80,
      "sku": "PROD-080",
      "nombre": "Lampara Led MR-16",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 81,
      "sku": "PROD-081",
      "nombre": "Lampara FLC Lineal",
      "stock": "20.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 82,
      "sku": "PROD-082",
      "nombre": "LUM SOB TECH",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 83,
      "sku": "PROD-083",
      "nombre": "LUM BL FLAT",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 84,
      "sku": "PROD-084",
      "nombre": "Lampara Led Illux TL-1530",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 2>"
    },
    {
      "id": 85,
      "sku": "PROD-085",
      "nombre": "Cepillo Lava Vidrios",
      "stock": "2.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 86,
      "sku": "PROD-086",
      "nombre": "Disco Melamina 20",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 87,
      "sku": "PROD-087",
      "nombre": "Disco Bonette 19",
      "stock": "6.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 88,
      "sku": "PROD-088",
      "nombre": "Guantes Rojo 9",
      "stock": "14.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 89,
      "sku": "PROD-089",
      "nombre": "Franela Roja",
      "stock": "25.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 90,
      "sku": "PROD-090",
      "nombre": "Franela Gris",
      "stock": "25.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 91,
      "sku": "PROD-091",
      "nombre": "Atomizador 1/2 lt",
      "stock": "19.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 92,
      "sku": "PROD-092",
      "nombre": "Disco de piso Canela 19",
      "stock": "9.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 93,
      "sku": "PROD-093",
      "nombre": "Disco de piso Azul 19",
      "stock": "5.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 94,
      "sku": "PROD-094",
      "nombre": "Limpiador para vidrios Windex",
      "stock": "12.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 95,
      "sku": "PROD-095",
      "nombre": "Fibra para Trastes Verde con Amarillo",
      "stock": "20.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 96,
      "sku": "PROD-096",
      "nombre": "Micro Fibra",
      "stock": "30.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 97,
      "sku": "PROD-097",
      "nombre": "Master Trapeador",
      "stock": "9.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 98,
      "sku": "PROD-098",
      "nombre": "Cuñas de 3 Pulgadas",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 99,
      "sku": "PROD-099",
      "nombre": "Espátula Flexible de 2 pulgadas",
      "stock": "0.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 100,
      "sku": "PROD-100",
      "nombre": "Dispensador de Jabón ",
      "stock": "2.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 101,
      "sku": "PROD-101",
      "nombre": "Dispensador de Toalla",
      "stock": "2.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 102,
      "sku": "PROD-102",
      "nombre": "Dispensador de Papel Jumbo",
      "stock": "2.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 103,
      "sku": "PROD-103",
      "nombre": "Cepillos Lava",
      "stock": "5.00",
      "categoria": "<CategoriaProducto 1>"
    },
    {
      "id": 104,
      "sku": "PROD-104",
      "nombre": "Repuesto par Master Trapeador",
      "stock": "1.00",
      "categoria": "<CategoriaProducto 1>"
    }
  ],
  "requisiciones": [
    {
      "id": 1,
      "numero": "REQ-061025-001",
      "usuario": 9,
      "estado": "Entregada"
    },
    {
      "id": 2,
      "numero": "REQ-061025-002",
      "usuario": 8,
      "estado": "Entregada"
    },
    {
      "id": 3,
      "numero": "REQ-061025-003",
      "usuario": 12,
      "estado": "Entregada"
    },
    {
      "id": 4,
      "numero": "REQ-061025-004",
      "usuario": 7,
      "estado": "Entregada"
    },
    {
      "id": 5,
      "numero": "REQ-061025-005",
      "usuario": 14,
      "estado": "Entregada"
    },
    {
      "id": 6,
      "numero": "REQ-071025-006",
      "usuario": 13,
      "estado": "Entregada"
    },
    {
      "id": 7,
      "numero": "REQ-091025-007",
      "usuario": 4,
      "estado": "Entregada"
    },
    {
      "id": 8,
      "numero": "REQ-131025-008",
      "usuario": 9,
      "estado": "Entregada"
    },
    {
      "id": 9,
      "numero": "REQ-131025-009",
      "usuario": 11,
      "estado": "Entregada"
    },
    {
      "id": 10,
      "numero": "REQ-131025-010",
      "usuario": 14,
      "estado": "Entregada"
    },
    {
      "id": 11,
      "numero": "REQ-131025-011",
      "usuario": 12,
      "estado": "Entregada"
    },
    {
      "id": 12,
      "numero": "REQ-131025-012",
      "usuario": 8,
      "estado": "Entregada"
    },
    {
      "id": 13,
      "numero": "REQ-131025-013",
      "usuario": 8,
      "estado": "Entregada"
    },
    {
      "id": 14,
      "numero": "REQ-131025-014",
      "usuario": 7,
      "estado": "Entregada"
    },
    {
      "id": 15,
      "numero": "REQ-131025-015",
      "usuario": 4,
      "estado": "Entregada"
    },
    {
      "id": 16,
      "numero": "REQ-181025-016",
      "usuario": 11,
      "estado": "Entregada"
    },
    {
      "id": 17,
      "numero": "REQ-181025-017",
      "usuario": 14,
      "estado": "Entregada"
    },
    {
      "id": 18,
      "numero": "REQ-201025-018",
      "usuario": 9,
      "estado": "Entregada"
    },
    {
      "id": 19,
      "numero": "REQ-201025-019",
      "usuario": 8,
      "estado": "Entregada"
    },
    {
      "id": 20,
      "numero": "REQ-201025-020",
      "usuario": 12,
      "estado": "Entregada"
    },
    {
      "id": 21,
      "numero": "REQ-201025-021",
      "usuario": 7,
      "estado": "Entregada"
    },
    {
      "id": 22,
      "numero": "REQ-201025-022",
      "usuario": 4,
      "estado": "Entregada"
    },
    {
      "id": 23,
      "numero": "REQ-251025-023",
      "usuario": 10,
      "estado": "Entregada"
    },
    {
      "id": 24,
      "numero": "REQ-271025-024",
      "usuario": 11,
      "estado": "Entregada"
    },
    {
      "id": 25,
      "numero": "REQ-271025-025",
      "usuario": 13,
      "estado": "Entregada"
    },
    {
      "id": 26,
      "numero": "REQ-281025-026",
      "usuario": 7,
      "estado": "Entregada"
    },
    {
      "id": 27,
      "numero": "REQ-281025-027",
      "usuario": 14,
      "estado": "Entregada"
    },
    {
      "id": 28,
      "numero": "REQ-281025-028",
      "usuario": 12,
      "estado": "Entregada"
    },
    {
      "id": 29,
      "numero": "REQ-281025-029",
      "usuario": 10,
      "estado": "Entregada"
    },
    {
      "id": 30,
      "numero": "REQ-281025-030",
      "usuario": 8,
      "estado": "Entregada"
    },
    {
      "id": 31,
      "numero": "REQ-281025-031",
      "usuario": 9,
      "estado": "Entregada"
    },
    {
      "id": 32,
      "numero": "REQ-291025-032",
      "usuario": 4,
      "estado": "Entregada"
    },
    {
      "id": 33,
      "numero": "REQ-311025-033",
      "usuario": 5,
      "estado": "Entregada"
    },
    {
      "id": 34,
      "numero": "REQ-031125-034",
      "usuario": 11,
      "estado": "Entregada"
    },
    {
      "id": 35,
      "numero": "REQ-041125-035",
      "usuario": 12,
      "estado": "Entregada"
    },
    {
      "id": 36,
      "numero": "REQ-041125-036",
      "usuario": 9,
      "estado": "Entregada"
    },
    {
      "id": 37,
      "numero": "REQ-041125-037",
      "usuario": 8,
      "estado": "Entregada"
    },
    {
      "id": 38,
      "numero": "REQ-041125-038",
      "usuario": 7,
      "estado": "Entregada"
    },
    {
      "id": 39,
      "numero": "REQ-041125-039",
      "usuario": 6,
      "estado": "Entregada"
    },
    {
      "id": 40,
      "numero": "REQ-041125-040",
      "usuario": 4,
      "estado": "Entregada"
    },
    {
      "id": 41,
      "numero": "REQ-051125-041",
      "usuario": 6,
      "estado": "Entregada"
    },
    {
      "id": 42,
      "numero": "REQ-061125-042",
      "usuario": 4,
      "estado": "Entregada"
    },
    {
      "id": 43,
      "numero": "REQ-101125-043",
      "usuario": 11,
      "estado": "Entregada"
    },
    {
      "id": 44,
      "numero": "REQ-101125-044",
      "usuario": 13,
      "estado": "Entregada"
    },
    {
      "id": 45,
      "numero": "REQ-111125-045",
      "usuario": 7,
      "estado": "Entregada"
    },
    {
      "id": 46,
      "numero": "REQ-111125-046",
      "usuario": 12,
      "estado": "Entregada"
    },
    {
      "id": 47,
      "numero": "REQ-111125-047",
      "usuario": 9,
      "estado": "Entregada"
    },
    {
      "id": 48,
      "numero": "REQ-111125-048",
      "usuario": 8,
      "estado": "Entregada"
    },
    {
      "id": 49,
      "numero": "REQ-111125-049",
      "usuario": 4,
      "estado": "Entregada"
    },
    {
      "id": 50,
      "numero": "REQ-121125-050",
      "usuario": 6,
      "estado": "Entregada"
    },
    {
      "id": 51,
      "numero": "REQ-121125-051",
      "usuario": 5,
      "estado": "Entregada"
    },
    {
      "id": 52,
      "numero": "REQ-131125-052",
      "usuario": 7,
      "estado": "Entregada"
    },
    {
      "id": 53,
      "numero": "REQ-141125-053",
      "usuario": 8,
      "estado": "Entregada"
    },
    {
      "id": 54,
      "numero": "REQ-141125-054",
      "usuario": 11,
      "estado": "Entregada"
    },
    {
      "id": 55,
      "numero": "REQ-141125-055",
      "usuario": 4,
      "estado": "Entregada"
    },
    {
      "id": 56,
      "numero": "REQ-181125-056",
      "usuario": 6,
      "estado": "Entregada"
    },
    {
      "id": 57,
      "numero": "REQ-191125-057",
      "usuario": 4,
      "estado": "Entregada"
    },
    {
      "id": 58,
      "numero": "REQ-191125-058",
      "usuario": 7,
      "estado": "Entregada"
    },
    {
      "id": 59,
      "numero": "REQ-191125-059",
      "usuario": 12,
      "estado": "Entregada"
    },
    {
      "id": 60,
      "numero": "REQ-191125-060",
      "usuario": 10,
      "estado": "Entregada"
    },
    {
      "id": 61,
      "numero": "REQ-191125-061",
      "usuario": 11,
      "estado": "Entregada"
    },
    {
      "id": 62,
      "numero": "REQ-191125-062",
      "usuario": 9,
      "estado": "Entregada"
    },
    {
      "id": 63,
      "numero": "REQ-211125-063",
      "usuario": 6,
      "estado": "Entregada"
    },
    {
      "id": 64,
      "numero": "REQ-241125-064",
      "usuario": 13,
      "estado": "Entregada"
    },
    {
      "id": 65,
      "numero": "REQ-011225-065",
      "usuario": 13,
      "estado": "Entregada"
    },
    {
      "id": 66,
      "numero": "REQ-151225-066",
      "usuario": 13,
      "estado": "Entregada"
    },
    {
      "id": 67,
      "numero": "REQ-171225-067",
      "usuario": 15,
      "estado": "Entregada"
    },
    {
      "id": 68,
      "numero": "REQ-181225-068",
      "usuario": 10,
      "estado": "Entregada"
    },
    {
      "id": 69,
      "numero": "REQ-221225-069",
      "usuario": 5,
      "estado": "Entregada"
    },
    {
      "id": 70,
      "numero": "REQ-221225-070",
      "usuario": 4,
      "estado": "Entregada"
    },
    {
      "id": 71,
      "numero": "REQ-221225-071",
      "usuario": 9,
      "estado": "Entregada"
    },
    {
      "id": 72,
      "numero": "REQ-221225-072",
      "usuario": 7,
      "estado": "Entregada"
    },
    {
      "id": 73,
      "numero": "REQ-291225-073",
      "usuario": 15,
      "estado": "Entregada"
    },
    {
      "id": 74,
      "numero": "REQ-291225-074",
      "usuario": 8,
      "estado": "Entregada"
    },
    {
      "id": 75,
      "numero": "REQ-291225-075",
      "usuario": 12,
      "estado": "Entregada"
    },
    {
      "id": 76,
      "numero": "REQ-291225-076",
      "usuario": 4,
      "estado": "Entregada"
    },
    {
      "id": 77,
      "numero": "REQ-291225-077",
      "usuario": 13,
      "estado": "Entregada"
    }
  ],
  "compras": [
    {
      "id": 1,
      "numero": "OC-859",
      "proveedor": 1,
      "estado": "Completada",
      "evidencia": "orden_1_20251229_092300.jpeg"
    },
    {
      "id": 2,
      "numero": "OC-865",
      "proveedor": 2,
      "estado": "Completada",
      "evidencia": "orden_2_20251229_094626.pdf"
    },
    {
      "id": 3,
      "numero": "OC-891",
      "proveedor": 3,
      "estado": "Completada",
      "evidencia": "orden_3_20251229_100721.jpeg"
    },
    {
      "id": 4,
      "numero": "OC-890",
      "proveedor": 1,
      "estado": "Completada",
      "evidencia": "orden_4_20251229_103820.pdf"
    },
    {
      "id": 5,
      "numero": "OC-894",
      "proveedor": 4,
      "estado": "Completada",
      "evidencia": "orden_5_20251229_105538.jpeg"
    },
    {
      "id": 6,
      "numero": "OC-892",
      "proveedor": 2,
      "estado": "Completada",
      "evidencia": "orden_6_20251229_110749.pdf"
    },
    {
      "id": 7,
      "numero": "OC-908",
      "proveedor": 1,
      "estado": "Completada",
      "evidencia": null
    },
    {
      "id": 8,
      "numero": "OC-909",
      "proveedor": 3,
      "estado": "Completada",
      "evidencia": "orden_8_20251229_164714.pdf"
    },
    {
      "id": 9,
      "numero": "OC-910",
      "proveedor": 2,
      "estado": "Completada",
      "evidencia": "orden_9_20251229_163637.pdf"
    },
    {
      "id": 10,
      "numero": "OC-INICIAL",
      "proveedor": 5,
      "estado": "Completada",
      "evidencia": null
    },
    {
      "id": 11,
      "numero": "OC-927",
      "proveedor": 3,
      "estado": "Completada",
      "evidencia": null
    },
    {
      "id": 12,
      "numero": "OC-926",
      "proveedor": 1,
      "estado": "Completada",
      "evidencia": null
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
    },
    {
      "id": 11,
      "nombre": "Rodrigo Padilla Salazar",
      "email": "rodrigo.salazar@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 12,
      "nombre": "Rosa Isela",
      "email": "rosa.isela@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 13,
      "nombre": "Sara Martinez",
      "email": "sara.martinez@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 14,
      "nombre": "Sebastian Pérez",
      "email": "sebastian.perez@pinfra.com.mx",
      "rol": "Usuario"
    },
    {
      "id": 15,
      "nombre": "Oralia Martinez Rodriguez",
      "email": "oralia.martinez@pinfra.com.mx",
      "rol": "Usuario"
    }
  ]
};
