import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI,APIStatusError,APITimeoutError,RateLimitError
load_dotenv()
api_key=os.getenv("ROUTER_KEY")
client=OpenAI(base_url="https://openrouter.ai/api/v1",api_key=api_key)
st.title("Chatbot...")
st.header("Hi!")

if "messages" not in st.session_state:
 st.session_state.messages=st.session_state.messages
if "input_tokens" not in st.session_state:
   st.session_state.input_tokens=st.session_state.input_tokens[-25:]
if "output_tokens" not in st.session_state:
    st.session_state.output_tokens= st.session_state.output_tokens[-25:]
if "total_cost" not in st.session_state:
   st.session_state.total_cost=0.0

question=st.chat_input("User ")
 #st.write(question)
if question:
 st.session_state.messages.append({"role":"user","content":question})
 #if st.session_state.messages:
 for str in st.session_state.messages:
    st.write(f"{str["role"]}:{str["content"]}")
 instructions="""
              <role>
              You are a chatbot assistant
              </role>
              <context>
              Users can ask any type of questions from any domain
              Understand their level of knowledge 
              </context>
              <task>
              Answer the questions clearly in simple language.
              Provide direct answers to the queries.
              </task>
                     """
 try:  
  response=client.responses.create(
        model="gpt-4o-mini",
        instructions=instructions,
        input=st.session_state.messages,
        temperature=0.5,
        top_p=0.9,
        stream=True
    )
  answer=""
  output=st.empty()
  for event in response:
    if event.type =="response.output_text.delta":
        answer+=event.delta
        output.write(f"assistant: {answer}")
    elif event.type =="response.completed":
         iptokens=event.response.usage.input_tokens
         optokens=event.response.usage.output_tokens
         ipcost=(iptokens*0.15)/1000000
         opcost=(optokens*0.60)/1000000
         st.session_state.total_cost=ipcost+opcost
         st.session_state.input_tokens.append(iptokens)
         st.session_state.output_tokens.append(optokens)
         st.session_state.messages.append({"role":"assistant","content":answer})
         print("input tokens:",st.session_state.input_tokens)
         print("output tokens:",st.session_state.output_tokens)
         print("Total cost per request: ",st.session_state.total_cost)
 except APIStatusError as se:
    st.error(f"API Error: {se.status_code}")
 except APITimeoutError as te:
  st.error(f"Timeout Error: {te}")
 except RateLimitError as re:
  st.error(f"Rate Limit Error: {re}")
st.session_state.messages=st.session_state.messages[-50:]
st.session_state.input_tokens=st.session_state.input_tokens[-25:]
st.session_state.output_tokens=st.session_state.output_tokens[-25:]




