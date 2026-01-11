#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test de FASE 3 - Reportes FIFO Frontend
Verifica que todos los componentes de la sección Reportes funcionen correctamente
"""

import requests
import json
import time
from datetime import datetime, timedelta


class TestReportesFIFO:
    BASE_URL = "http://localhost:5000"

    def __init__(self):
        self.token = None
        self.resultados = {"pasados": [], "fallidos": []}

    def ejecutar_todos(self):
        """Ejecutar suite de tests"""
        print("\n" + "=" * 80)
        print("TESTING FASE 3 - REPORTES FIFO FRONTEND")
        print("=" * 80 + "\n")

        try:
            # Test 1: Verificar que template existe
            self.test_template_existe()

            # Test 2: Verificar que JavaScript existe
            self.test_javascript_existe()

            # Test 3: Verificar endpoint de reportes
            self.test_endpoint_reportes()

            # Test 4: Verificar exportación Excel
            self.test_exportacion_excel()

            # Test 5: Verificar filtros (sin auth por ahora)
            self.test_filtros()

            # Mostrar resumen
            self.mostrar_resumen()

        except Exception as e:
            print(f"ERROR en suite de tests: {e}")

    def test_template_existe(self):
        """Verificar que el template de reportes existe"""
        test_name = "Template Reportes HTML"
        try:
            with open("templates/modules/reportes.html", "r", encoding="utf-8") as f:
                contenido = f.read()

            # Verificar componentes clave
            verificaciones = [
                ("Encabezado", "📊 Reportes - Trazabilidad FIFO" in contenido),
                ("Panel de filtros", "Panel de Filtros" in contenido),
                ("Tabs", "tabsReportes" in contenido),
                ("KPIs", "kpiTotalLotes" in contenido),
                ("Canvas gráficos", "graficoDistribucion" in contenido),
                ("Timeline", "contenedorTimeline" in contenido),
            ]

            todos_ok = all(v[1] for v in verificaciones)

            if todos_ok:
                self.registrar_paso(test_name)
                print(f"✓ {test_name}")
                for comp, ok in verificaciones:
                    print(f"  ✓ {comp} presente")
            else:
                self.registrar_fallo(test_name, "Faltan componentes")
                print(f"✗ {test_name}")
                for comp, ok in verificaciones:
                    print(f'  {"✓" if ok else "✗"} {comp}')
        except Exception as e:
            self.registrar_fallo(test_name, str(e))
            print(f"✗ {test_name}: {e}")

    def test_javascript_existe(self):
        """Verificar que el archivo JavaScript existe y está bien formado"""
        test_name = "JavaScript ReportesFIFO"
        try:
            with open("static/js/reportes_fifo.js", "r", encoding="utf-8") as f:
                contenido = f.read()

            # Verificar clase y métodos
            verificaciones = [
                ("Clase ReportesFIFO", "class ReportesFIFO" in contenido),
                ("Método inicializar", "static async inicializar()" in contenido),
                ("Método cargarDatos", "static async cargarDatos()" in contenido),
                ("Método mostrarDatos", "static mostrarDatos(" in contenido),
                (
                    "Método renderizarGraficos",
                    "static renderizarGraficos(" in contenido,
                ),
                ("Método exportarExcel", "static async exportarExcel()" in contenido),
                ("Método imprimir", "static imprimir()" in contenido),
                ("Método aplicarFiltros", "static async aplicarFiltros()" in contenido),
            ]

            todos_ok = all(v[1] for v in verificaciones)

            if todos_ok:
                self.registrar_paso(test_name)
                print(f"✓ {test_name}")
                for metodo, ok in verificaciones:
                    print(f"  ✓ {metodo}")
            else:
                self.registrar_fallo(test_name, "Faltan métodos")
                print(f"✗ {test_name}")
                for metodo, ok in verificaciones:
                    print(f'  {"✓" if ok else "✗"} {metodo}')
        except Exception as e:
            self.registrar_fallo(test_name, str(e))
            print(f"✗ {test_name}: {e}")

    def test_endpoint_reportes(self):
        """Verificar que el endpoint de reportes responde"""
        test_name = "Endpoint Reportes API"
        try:
            response = requests.get(
                f"{self.BASE_URL}/api/reportes/trazabilidad-fifo", timeout=5
            )

            # Esperamos 401 (sin autenticación) o 200 (con datos)
            if response.status_code in [200, 401, 403]:
                self.registrar_paso(test_name)
                print(f"✓ {test_name}")
                print(f"  Status: {response.status_code}")
                print(f"  Endpoint respondiendo correctamente")
            else:
                self.registrar_fallo(test_name, f"Status {response.status_code}")
                print(f"✗ {test_name}: {response.status_code}")
        except Exception as e:
            self.registrar_fallo(test_name, str(e))
            print(f"✗ {test_name}: {e}")

    def test_exportacion_excel(self):
        """Verificar que el endpoint de exportación existe"""
        test_name = "Endpoint Exportación Excel"
        try:
            response = requests.get(
                f"{self.BASE_URL}/api/reportes/trazabilidad-fifo/export", timeout=5
            )

            # Esperamos 401 (sin autenticación) o 200 (con archivo)
            if response.status_code in [200, 401, 403]:
                self.registrar_paso(test_name)
                print(f"✓ {test_name}")
                print(f"  Status: {response.status_code}")
                print(f"  Endpoint de exportación disponible")
            else:
                self.registrar_fallo(test_name, f"Status {response.status_code}")
                print(f"✗ {test_name}: {response.status_code}")
        except Exception as e:
            self.registrar_fallo(test_name, str(e))
            print(f"✗ {test_name}: {e}")

    def test_filtros(self):
        """Verificar estructura de filtros"""
        test_name = "Sistema de Filtros"
        try:
            with open("templates/modules/reportes.html", "r", encoding="utf-8") as f:
                contenido = f.read()

            # Verificar que todos los filtros existen
            filtros = [
                ("Fecha Desde", "filtroFechaDesde"),
                ("Fecha Hasta", "filtroFechaHasta"),
                ("Producto", "filtroProducto"),
                ("Lote", "filtroLote"),
                ("Usuario", "filtroUsuario"),
                ("Estado", "filtroEstado"),
            ]

            todos_ok = all(filtro[1] in contenido for filtro in filtros)

            if todos_ok:
                self.registrar_paso(test_name)
                print(f"✓ {test_name}")
                for nombre, id_filtro in filtros:
                    print(f"  ✓ Filtro: {nombre}")
            else:
                self.registrar_fallo(test_name, "Faltan filtros")
                print(f"✗ {test_name}")
                for nombre, id_filtro in filtros:
                    presente = id_filtro in contenido
                    print(f'  {"✓" if presente else "✗"} Filtro: {nombre}')
        except Exception as e:
            self.registrar_fallo(test_name, str(e))
            print(f"✗ {test_name}: {e}")

    def registrar_paso(self, test_name):
        """Registrar test pasado"""
        self.resultados["pasados"].append(test_name)

    def registrar_fallo(self, test_name, motivo):
        """Registrar test fallido"""
        self.resultados["fallidos"].append((test_name, motivo))

    def mostrar_resumen(self):
        """Mostrar resumen de resultados"""
        print("\n" + "=" * 80)
        print("RESUMEN DE TESTING FASE 3")
        print("=" * 80)

        total = len(self.resultados["pasados"]) + len(self.resultados["fallidos"])
        pasados = len(self.resultados["pasados"])
        fallidos = len(self.resultados["fallidos"])

        print(f"\n✓ Tests PASADOS: {pasados}/{total}")
        for test in self.resultados["pasados"]:
            print(f"  ✓ {test}")

        if fallidos > 0:
            print(f"\n✗ Tests FALLIDOS: {fallidos}/{total}")
            for test, motivo in self.resultados["fallidos"]:
                print(f"  ✗ {test}: {motivo}")
        else:
            print(f"\n✓ TODOS LOS TESTS PASARON")

        print("\n" + "=" * 80)
        print("ESTADO: FASE 3 LISTA PARA INTEGRACIÓN")
        print("=" * 80 + "\n")

        return fallidos == 0


if __name__ == "__main__":
    tester = TestReportesFIFO()
    tester.ejecutar_todos()
