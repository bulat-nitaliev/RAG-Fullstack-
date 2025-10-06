from app.core.config import settings
from langchain_community.chat_models.gigachat import GigaChat
from dataclasses import dataclass
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


@dataclass
class GigaChatClient:
  api_key: set

  def get_llm(self, query:str)->str:
    giga = GigaChat(credentials=self.api_key)
    return giga

  def generate_answer(self, system_prompt: str, user_message: str):
    messages = [
      ("system", "{system_prompt}"),
      ("human","{user_message}")
    ]

    prompt = ChatPromptTemplate(messages=messages)

    chain = prompt | self.get_llm() | StrOutputParser()

    return chain.invoke()


