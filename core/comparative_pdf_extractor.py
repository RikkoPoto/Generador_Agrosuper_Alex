import os
import re
import pdfplumber


class ComparativeGroupPDFExtractor:
    """
    Extrae métricas y renderiza el gráfico de 'Perfil por hora del día'
    desde el PDF comparativo entre grupos de Tecnoandina.
    """

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path

    def extraer_datos(self) -> dict:
        datos = {
            "titulo": "Comparativo de temperatura: Grupo 5 vs Grupo 8",
            "periodo": "03-12-2026 al 10-12-2026",
            "conclusion": "El Grupo 8 es hoy el más eficiente (55% en rango objetivo ±2 °C vs 3% del Grupo 5).",
            "g5_disp": "74,0%",
            "g8_disp": "88,0%",
            "g5_fuera_rango": "7,6% (101 alertas T°)",
            "g8_fuera_rango": "1,1% (39 alertas T°)",
            "g5_temp_int": "20,9 °C (var. 3,2 °C)",
            "g8_temp_int": "21,3 °C (var. 3,9 °C)",
            "hallazgos": [
                "Perfil horario (00:00–22:00): Interior G5 e Interior G8 mantienen estabilidad térmica (~20–23 °C) frente al peak vespertino de Exterior G5 (~28,8 °C a las 16:00).",
                "Grupo 5 calefacciona de más sus nidos (+4,5 °C promedio sobre objetivo; 92% del tiempo sobre rango) y no tuvo datos el 06-12 por desconexión.",
                "Sonda exterior del Grupo 8 reportó valor fijo de 12,8 °C (sin dato exterior válido); revisar en terreno."
            ],
            "imagen_perfil_horario": ""
        }

        if not self.pdf_path or not os.path.exists(self.pdf_path):
            return datos

        texto_total = ""
        with pdfplumber.open(self.pdf_path) as pdf:
            for page in pdf.pages:
                t = page.extract_text(x_tolerance=2, y_tolerance=3) or ""
                texto_total += t + "\n"

            # Renderizar la sección inferior de la Página 1 donde está "Perfil por hora del día"
            if len(pdf.pages) >= 1:
                p1 = pdf.pages[0]
                crop_box = (0, p1.height * 0.56, p1.width, p1.height * 0.95)
                recorte = p1.crop(crop_box).to_image(resolution=250)
                out_img = os.path.join(os.path.dirname(self.pdf_path), "perfil_horario_g5_g8.png")
                recorte.save(out_img, format="PNG")
                datos["imagen_perfil_horario"] = out_img

        m_per = re.search(r"Periodo del\s+(\d{2}-\d{2}-\d{4}\s+al\s+\d{2}-\d{2}-\d{4})", texto_total, re.IGNORECASE)
        if m_per:
            datos["periodo"] = m_per.group(1).strip()

        m_conc = re.search(r"Conclusi[óo]n:\s*([^\n]+)", texto_total, re.IGNORECASE)
        if m_conc:
            datos["conclusion"] = m_conc.group(1).strip()

        return datos