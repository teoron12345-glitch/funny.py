import streamlit as st
import itertools
import re
import pandas as pd

# ---------- Generador de tabla ----------
def generar_tabla(expresion):
    # 1. Detectar variables (letras individuales)
    variables = sorted(set(re.findall(r'\b[a-zA-Z]\b', expresion)))
    
    if not variables:
        st.error("No se detectaron variables (letras) en la expresión.")
        return None
    
    # 2. Preparar la expresión para Python
    expr_eval = expresion
    
    # Manejo de Bicondicional <-> (usamos ==)
    expr_eval = expr_eval.replace('<->', ' == ')
    
    # Manejo de Implicación -> 
    # Truco lógico: en Python, (A <= B) para booleanos funciona exactamente 
    # como la implicación material (A -> B).
    expr_eval = expr_eval.replace('->', ' <= ')
    
    # Otros reemplazos estándar para que sea amigable
    expr_eval = expr_eval.replace('&', ' and ')
    expr_eval = expr_eval.replace('|', ' or ')
    expr_eval = expr_eval.replace('~', ' not ')
    expr_eval = expr_eval.replace('!', ' not ')
    expr_eval = expr_eval.replace('and', ' and ')
    expr_eval = expr_eval.replace('or', ' or ')
    expr_eval = expr_eval.replace('not', ' not ')

    # 3. Generar combinaciones y evaluar
    filas = []
    for valores in itertools.product([False, True], repeat=len(variables)):
        entorno = dict(zip(variables, valores))
        try:
            # Evaluamos la expresión
            resultado = eval(expr_eval, {"__builtins__": None}, entorno)
            
            # CONVERSIÓN A 0 Y 1
            fila = [int(v) for v in valores] + [int(resultado)]
            filas.append(fila)
        except Exception as e:
            st.error(f"Error de sintaxis: {e}. Revisa los paréntesis o conectivos.")
            return None
    
    columnas = variables + ["Resultado"]
    df = pd.DataFrame(filas, columns=columnas)
    return df

# ---------- Interfaz Streamlit ----------
st.set_page_config(page_title="Tabla de Verdad 0/1", page_icon="🤖")

# --- AQUÍ SE AGREGA LA IMAGEN ---
try:
    # Intentamos cargar la imagen. Si no existe, no detiene el programa.
    st.image("meme.png", width=200) 
except:
    st.warning("⚠️ No se encontró el archivo 'meme.png'. Asegúrate de guardarlo en la misma carpeta.")

st.title("🤖 Generador de Tablas de Verdad")
st.write("Calcula la tabla de verdad usando **0 (Falso)** y **1 (Verdadero)**.")

st.markdown("""
**Simbología:**
- **Negación:** `~` o `not`
- **Conjunción:** `&` o `and`
- **Disyunción:** `|` o `or`
- **Implicación:** `->`
- **Bicondicional:** `<->`
""")

expresion = st.text_input("✍️ Ingrese la expresión lógica:", value="p -> q")

if st.button("Generar tabla"):
    if expresion.strip() == "":
        st.warning("Escribe algo primero.")
    else:
        df = generar_tabla(expresion)
        
        if df is not None:
            st.subheader("Resultado:")
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Análisis
            col_resultado = df["Resultado"]
            if col_resultado.all() == 1:
                st.success("✅ **TAUTOLOGÍA**")
            elif col_resultado.all() == 0:
                st.error("❌ **CONTRADICCIÓN**")
            else:
                st.info("ℹ️ **CONTINGENCIA**")
