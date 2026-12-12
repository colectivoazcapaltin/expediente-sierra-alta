# `datos-ciudadania/` — Ventanilla de Propuestas y Evidencia Comunitaria

Carpeta de recepción y resguardo documental para las propuestas, actas, oficios y anexos ciudadanos vinculados al **Proyecto YOLITLI — Ecosistema Yolitli y Ciudad Iconnical** y al **Colectivo Azcapaltin / Lugar de Hormigas**, bajo la línea conceptual y de autoría de **Mauro Brian Ulisses Corona Márquez**.

---

## 1. Propósito de la carpeta

Esta carpeta concentra los insumos aportados por comunidades, comités, cabildos y ciudadanía de la **Sierra Alta de Hidalgo** (con foco en municipios como Molango de Escamilla, Lolotla, Xochicoatlán, Tlanchinol y Tepehuacán de Guerrero, así como el seguimiento del expediente **CDHEH VT.H-0158-26** y folios de transparencia asociados).

Los archivos aquí reunidos alimentan el análisis de las líneas estratégicas **AI-01 a AI-08** (*Agenda Iconnical 2030*) y la **Matriz Progresiva Inversa (2026–2036)**, visibles en los módulos del repositorio:

* `modulo-siguiente.html` — Tablero de seguimiento, visor de notas (`proyecto-yolitli/`) y gestor de expedientes (`propuestas-yolitli.json`).
* `modulo-comunitario-propuestas.html` — Ventanilla de registro de propuestas comunitarias y anexos (PDF e imágenes).

---

## 2. Protocolo obligatorio de blindaje (Reglamento 04)

Antes de subir, publicar o vincular cualquier archivo en `datos-ciudadania/` o en las fichas y módulos públicos del repositorio, debe aplicarse el **Reglamento 04** (*Comunicación Pública, Community Management y Blindaje de Anonimización / Hard Guardrails*), en concordancia con los criterios de confidencialidad y defensa de derechos humanos del **Reglamento 05**:

1. **Anonimización y protección de datos personales:**
   * Eliminar o testar nombres completos de particulares, personas denunciantes, testigos, menores de edad o ciudadanos no públicos cuando no exista consentimiento expreso o interés público documentado en acto de autoridad.
   * Suprimir CURP, RFC, domicilios particulares, teléfonos, correos personales, firmas autógrafas de particulares, placas o datos sensibles.
2. **Trazabilidad institucional y probatoria:**
   * Conservar datos de identificación pública de actos de gobierno (números de oficio, actas de sesión, folios de Plataforma Nacional de Transparencia —PNT—, expedientes administrativos o fechas de sesión) cuando sean pertinentes para el seguimiento cívico.
   * Registrar el origen territorial, la fecha de recepción y la línea estratégica (`AI-01` a `AI-08`) o expediente relacionado.
3. **Integridad del archivo:**
   * No alterar el sentido probatorio de documentos oficiales ni presentar borradores o transcripciones no verificadas como constancias certificadas.

---

## 3. Convención sugerida para nombres de archivo

Para mantener el orden del expediente y facilitar su consulta y curaduría, se recomienda nombrar los archivos en minúsculas, sin espacios ni caracteres especiales, usando guiones (`-`):

* **Propuestas comunitarias / actas:** `prop-[municipio]-[aaaa-mm-dd]-[clave-corta].pdf`
* **Evidencia fotográfica (anónima y blindada):** `evid-[municipio]-[aaaa-mm-dd]-[asunto-01].jpg`
* **Oficios o respuestas de transparencia:** `oficio-[folio-o-clave]-[aaaa-mm-dd].pdf`

*(Ejemplo: `prop-tlanchinol-2026-12-15-exh-002.pdf` o `evid-molango-2026-12-10-sede-01.webp`.)*

---

## 4. Flujo de integración al repositorio

1. **Registro o carga:** La propuesta y sus anexos (PDF o imágenes) se preparan o registran desde `modulo-comunitario-propuestas.html` o se incorporan al expediente correspondiente.
2. **Revisión de blindaje (Reglamento 04):** Se verifica que no existan datos personales expuestos ni vulneraciones de confidencialidad.
3. **Catalogación y vínculo:** Se asocia el expediente o nota a su línea estratégica (`AI-01`–`AI-08`) y se actualiza `proyecto-yolitli/propuestas-yolitli.json` mediante `modulo-siguiente.html` o el flujo de curaduría del colectivo.
4. **Publicación en GitHub:** Se sube el paquete validado al repositorio `colectivoazcapaltin/expediente-sierra-alta` dentro de `datos-ciudadania/`.

---

## 5. Autoría, licenciamiento y resguardo

* **Entidad promotora:** Colectivo Azcapaltin / Plataforma Cívica *Lugar de Hormigas*.
* **Línea doctrinal y autoría:** Mauro Brian Ulisses Corona Márquez.
* **Licencia y marco normativo:** **CC BY-NC-SA 4.0** (conforme a la LFDA / INDAUTOR y los reglamentos internos del Colectivo, incluyendo el **Reglamento 04**).
