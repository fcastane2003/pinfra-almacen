#!/usr/bin/env python3
"""
Crear un endpoint de debug para ver exactamente qué HTML está siendo servido
"""

from flask import Flask
from flask_cors import CORS

app = Flask(__name__)
CORS(app)


@app.route("/debug/requisiciones")
def debug_requisiciones():
    """Renderizar requisiciones.html y mostrar el HTML crudo"""
    from flask import render_template

    html = render_template("modules/requisiciones.html")

    # Buscar la barra de búsqueda
    if "campoBusquedaRequisicion" in html:
        return f"""
        <h1>✓ ENCONTRADO: campoBusquedaRequisicion</h1>
        <p>El HTML generado por Flask CONTIENE la barra de búsqueda.</p>
        <hr>
        <h2>Extracto del HTML:</h2>
        <pre>{html[html.find("campoBusquedaRequisicion")-500:html.find("campoBusquedaRequisicion")+500]}</pre>
        """
    else:
        return f"""
        <h1>✗ NO ENCONTRADO: campoBusquedaRequisicion</h1>
        <p>El HTML generado por Flask NO CONTIENE la barra de búsqueda.</p>
        <p>Tamaño del HTML: {len(html)} caracteres</p>
        <p>Primeros 1000 caracteres:</p>
        <pre>{html[:1000]}</pre>
        """


if __name__ == "__main__":
    app.run(debug=True, port=5001)
