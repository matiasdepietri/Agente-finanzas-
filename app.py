import streamlit as st
from agent.memory import crear_memoria, agregar_mensaje
from agent.loop import correr_agente

st.title("Asistente de Analytics")
st.caption("Consultá ventas, precios, stock y pronósticos")

if "memoria" not in st.session_state:
    st.session_state.memoria = crear_memoria()
    agregar_mensaje(st.session_state.memoria, "system", 
        "Eres un asistente de analytics para empresas. Podés analizar ventas, pronosticar, consultar productos y armar presupuestos.")

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for mensaje in st.session_state.mensajes:
    with st.chat_message(mensaje["role"]):
        st.write(mensaje["content"])

pregunta = st.chat_input("¿Qué querés saber?")

if pregunta:
    st.session_state.mensajes.append({"role": "user", "content": pregunta})
    with st.chat_message("user"):
        st.write(pregunta)

    agregar_mensaje(st.session_state.memoria, "user", pregunta)
    respuesta = correr_agente(st.session_state.memoria)
    agregar_mensaje(st.session_state.memoria, "assistant", respuesta)

    st.session_state.mensajes.append({"role": "assistant", "content": respuesta})
    with st.chat_message("assistant"):
        st.write(respuesta)