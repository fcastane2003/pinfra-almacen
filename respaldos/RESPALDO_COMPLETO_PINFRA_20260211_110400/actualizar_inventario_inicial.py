# Datos de inventario inicial proporcionados por el usuario
inventario_inicial_data = """
PROD-001	Aceite lustrador para madera Rojo Atomizador 3 en 1	5
PROD-002	Aceite lustrador para madera Rojo Botella 3 en 1	5
PROD-003	Ajax Amonia (g)	64
PROD-004	Ajax en Polvo	5
PROD-005	Alcohol en gel galon 10 (g) (Mant)	19
PROD-006	Alcohol en gel galon 20 (g) (Mant)	11
PROD-007	Aspiradoras (Mant)	4
PROD-008	Bolsa Gde 40x48	321
PROD-009	Bolsa Chica 24x24	5294
PROD-010	Bolsa Mediana 50x70	750
PROD-011	Bolsa Alta 60x90	250
PROD-012	Bomba destapacaños	4
PROD-013	Bote de basura residuos peligrosos (Mant)	7
PROD-014	Botes de basura chicos	93
PROD-015	Botes de basura grandes	7
PROD-016	Cepillo pelo de camello (vidrios)	3
PROD-017	Escoba plástico Hechicera	13
PROD-018	Cloralex	35
PROD-019	Cubeta Verde	5
PROD-020	Detergente en Polvo	3
PROD-021	Disco Bonet Blanco	1
PROD-022	Disco Bonet Canela	1
PROD-023	Disco Bonet Negro	3
PROD-024	Disco Bonet Verde	9
PROD-025	Easy off	4
PROD-026	Escoba de mijo	20
PROD-027	Escoba plastico grande	2
PROD-028	Fabuloso	22
PROD-029	Fibra Blanca	52
PROD-030	Fibra Negra	55
PROD-031	Fibra Verde	47
PROD-032	Franela Blanca	15
PROD-033	Guantes Amarillo 7	46
PROD-034	Guantes Amarillo 8	45
PROD-035	Guantes de nitrilo (Mant)	66
PROD-036	Guantes Rojo 7	-1
PROD-037	Guantes Rojo 8	17
PROD-038	Hipoclorito al 10%	68
PROD-039	Hipoclorito al 13% (Mant)	20
PROD-040	Jabon con cloro (g)	20
PROD-041	Desengrasante Solvoplus HP (Mant)	20
PROD-042	Jabon para Alfombras 10 kg Polvo	3
PROD-043	Jabon para trastes (g)	3
PROD-044	Jalador para Piso	7
PROD-045	Jalador para vidrios	4
PROD-046	Limpia vidrios Azul(g)	33
PROD-047	Limpiador multiusos (fabuloso g)	38
PROD-048	Limpiador p/acero inoxidable	1
PROD-049	Limpiador para madera - Pledge	10
PROD-050	Limpiador para piso de madera - Bruce	2
PROD-051	Limpiador para piso de madera - DU CHATEAU	2
PROD-052	Limpiador para pisos de madera - Alex	18
PROD-053	Limpiador para serpentines (Mant)	15
PROD-054	Masetas de mimbre (Mant)	7
PROD-055	Masetas de plastico color café (Mant)	10
PROD-056	Mechudo	31
PROD-057	Mechudo rojo	4
PROD-058	Micro Fibra Amarilla	34
PROD-059	Micro Fibra Amarilla Gde	5
PROD-060	Micro Fibra Azul	14
PROD-061	Micro Fibra Blanca	11
PROD-062	Micro Fibra Gris	1
PROD-063	Micro Fibra Verde	1
PROD-064	Mop	2
PROD-065	Papel Higienico (Rollo) Dalia	257
PROD-066	Papel Higienico Petalo (colchón)	106
PROD-067	Pastillas media luna sanitisantes	50
PROD-068	Pino del Bosque	18
PROD-069	Pinol	23
PROD-070	Recojedor metalico	7
PROD-071	Sanitizante Biodegradable Fercom (Mant)	65
PROD-072	Shampoo para manos (g)	0
PROD-073	Tapete anti salpicadura	10
PROD-074	Toalla (Rollo) PETALO	64
PROD-075	RESERVADO - Espacio para producto nuevo	0
PROD-076	Foco Led MR16	0
PROD-077	Tubo Led T8	0
PROD-078	Guantes Amarillo 9	0
PROD-079	Jerga Carpe	0
PROD-080	Lampara Led MR-16	0
PROD-081	Lampara FLC Lineal	0
PROD-082	LUM SOB TECH	0
PROD-083	LUM BL FLAT	0
PROD-084	Lampara Led Illux TL-1530	0
PROD-085	Jalador para vidrios con esponja	0
PROD-086	Disco Melamina 20	0
PROD-087	Disco Bonette 19	0
PROD-088	Guantes Rojo 9	0
PROD-089	Franela Roja	0
PROD-090	Franela Gris	0
PROD-091	Atomizador 1/2 lt	0
PROD-092	Disco de piso Canela 19	0
PROD-093	Disco de piso Azul 19	0
PROD-094	Limpiador para vidrios Windex	0
PROD-095	Fibra para Trastes Verde con Amarillo	0
PROD-096	Micro Fibra	0
PROD-097	Master Trapeador	0
PROD-098	Cuñas de 3 Pulgadas	0
PROD-099	Espátula Flexible de 2 pulgadas	0
PROD-100	Dispensador de Jabón	0
PROD-101	Dispensador de Toalla	0
PROD-102	Despachador de Papel Higienico	0
PROD-103	Cepillos Lava	0
PROD-104	Repuesto para Master Trapeador	0
"""

import sqlite3


def actualizar_inventario_inicial():
    """Actualizar el inventario inicial con los datos proporcionados por el usuario"""

    conn = conectar_db()
    cursor = conn.cursor()

    # Parsear los datos
    lineas = inventario_inicial_data.strip().split("\n")
    datos_inventario = {}

    for linea in lineas[1:]:  # Saltar la primera línea (encabezados)
        if linea.strip():
            partes = linea.split("\t")
            if len(partes) >= 3:
                sku = partes[0].strip()
                nombre = partes[1].strip()
                try:
                    inv_inicial = int(partes[2].strip().replace(",", ""))
                    datos_inventario[sku] = inv_inicial
                except ValueError:
                    print(
                        f"Error al convertir inventario inicial para {sku}: {partes[2]}"
                    )

    print("=== ACTUALIZANDO INVENTARIO INICIAL ===")
    print("SKU\t\tNombre\t\t\tInv Inicial Anterior\tInv Inicial Nuevo")
    print("-" * 90)

    actualizados = 0

    for sku, nuevo_inv_inicial in datos_inventario.items():
        # Obtener ID del producto
        cursor.execute("SELECT id FROM productos WHERE sku = ?", (sku,))
        producto = cursor.fetchone()

        if producto:
            producto_id = producto[0]

            # Obtener inventario inicial actual
            cursor.execute(
                """
                SELECT COALESCE(SUM(cantidad), 0)
                FROM movimientos_inventario
                WHERE producto_id = ? AND tipo = 'INVENTARIO_INICIAL'
            """,
                (producto_id,),
            )

            inv_anterior = cursor.fetchone()[0]

            # Actualizar el movimiento de inventario inicial
            cursor.execute(
                """
                UPDATE movimientos_inventario
                SET cantidad = ?
                WHERE producto_id = ? AND tipo = 'INVENTARIO_INICIAL'
            """,
                (nuevo_inv_inicial, producto_id),
            )

            # Obtener nombre del producto
            cursor.execute("SELECT nombre FROM productos WHERE sku = ?", (sku,))
            nombre = cursor.fetchone()[0]

            print(f"{sku}\t{nombre[:25]}\t{inv_anterior}\t\t\t{nuevo_inv_inicial}")
            actualizados += 1
        else:
            print(f"{sku}\tPRODUCTO NO ENCONTRADO")

    conn.commit()
    conn.close()

    print(f"\n=== RESUMEN ===")
    print(f"Productos actualizados: {actualizados}")
    print("✅ Inventario inicial actualizado con datos reales")


def conectar_db():
    return sqlite3.connect("instance/almacen_pinfra.db")


if __name__ == "__main__":
    actualizar_inventario_inicial()
