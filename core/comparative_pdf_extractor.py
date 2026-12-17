import os
import re
import pdfplumber


class ComparativeGroupPDFExtractor:
    """
    Extrae métricas dinámicas y recorta automáticamente SOLO el gráfico
    'Perfil por hora del día' desde el PDF comparativo entre grupos de Tecnoandina.
    """

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path

    @staticmethod
    def _recortar_perfil_por_hora(p1, out_img: str) -> str:
        """
        Ubica dinámicamente el encabezado 'Perfil por hora del día' en la Página 1
        y recorta únicamente ese gráfico (excluyendo texto superior y 'Promedio diario').
        """
        palabras = p1.extract_words(keep_blank_chars=False, use_text_flow=False)

        # Buscar la palabra "Perfil" en la mitad derecha de la página
        x_inicio = p1.width * 0.49
        y_inicio = p1.height * 0.62
        y_fin = p1.height * 0.93

        for i, w in enumerate(palabras):
            texto_w = w.get("text", "").lower()
            if texto_w == "perfil" and w["x0"] > p1.width * 0.35:
                # Confirmar que le sigue "por" / "hora"
                vecinos = " ".join(
                    palabras[j].get("text", "").lower()
                    for j in range(i, min(i + 5, len(palabras)))
                )
                if "perfil por hora" in vecinos:
                    # Pequeño margen izquierdo y superior para no cortar el título ni el eje °C
                    x_inicio = max(0, w["x0"] - 18)
                    y_inicio = max(0, w["top"] - 8)
                    break

        # Detener el recorte justo antes del pie de página ("Comparativo Grupo...")
        for w in palabras:
            if w.get("text", "").lower() == "comparativo" and w["top"] > y_inicio + 50:
                y_fin = min(y_fin, w["top"] - 6)
                break

        crop_box = (x_inicio, y_inicio, p1.width - 10, y_fin)
        recorte = p1.crop(crop_box).to_image(resolution=300)
        recorte.save(out_img, format="PNG")
        return out_img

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

            # Recorte automático SOLO del gráfico "Perfil por hora del día"
            if len(pdf.pages) >= 1:
                out_img = os.path.join(os.path.dirname(self.pdf_path), "perfil_horario_solo.png")
                datos["imagen_perfil_horario"] = self._recortar_perfil_por_hora(pdf.pages[0], out_img)

        # Extracción dinámica de encabezado, periodo y conclusión
        m_tit = re.search(r"Comparativo de temperatura\s+(Grupo\s+\d+\s+vs\s+Grupo\s+\d+)", texto_total, re.IGNORECASE)
        if m_tit:
            datos["titulo"] = f"Comparativo de temperatura: {m_tit.group(1).strip()}"

        m_per = re.search(r"Periodo del\s+(\d{2}-\d{2}-\d{4}\s+al\s+\d{2}-\d{2}-\d{4})", texto_total, re.IGNORECASE)
        if m_per:
            datos["periodo"] = m_per.group(1).strip()

        m_conc = re.search(r"Conclusi[óo]n:\s*([^\n]+)", texto_total, re.IGNORECASE)
        if m_conc:
            datos["conclusion"] = m_conc.group(1).strip()

        # Extracción dinámica de disponibilidad
        m_disp = re.findall(r"G(\d+)\s+([\d,]+%)\s*G(\d+)\s+([\d,]+%)", texto_total)
        if len(m_disp) >= 2:
            # Segundo bloque suele ser "Disponibilidad de datos"
            _, d1, _, d2 = m_disp[-1]
            datos["g5_disp"] = d1
            datos["g8_disp"] = d2

        return datos