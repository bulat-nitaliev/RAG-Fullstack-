from app.core.config import settings
from langchain_community.chat_models.gigachat import GigaChat
from dataclasses import dataclass
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


@dataclass
class GigaChatClient:
  api_key: set

  def get_llm(self)->str:
      giga = GigaChat(
          credentials=self.api_key,
          scope="GIGACHAT_API_PERS",  # обязательный scope для персонального API
          model="GigaChat-Pro",       # или "GigaChat" (базовая)
          temperature=0.1,
          max_tokens=1000,
          verify_ssl_certs=False      # отключить проверку SSL (если есть проблемы)
      )
      return giga

  async def generate_answer(self, system_prompt: str, user_message: str):
    messages = [
      ("system", "{system_prompt}"),
      ("human","{user_message}")
    ]

    prompt = ChatPromptTemplate(messages=messages)

    chain = prompt | self.get_llm() | StrOutputParser()

    answer = chain.invoke({"system_prompt": system_prompt, "user_message": user_message})
    print(answer)
    return answer


