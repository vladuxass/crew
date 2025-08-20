from crewai import Agent, Task, Crew, Process
import os

from dotenv import load_dotenv
load_dotenv()

os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

# Создаем агентов
seo_researcher = Agent(
    role="SEO-исследователь",
    goal="Анализировать конкурентов и находить ключевые слова для оптимизации",
    backstory="Опытный SEO-специалист с глубоким пониманием алгоритмов поисковых систем",
    verbose=True,
    allow_delegation=False
)

seo_writer = Agent(
    role="SEO-копирайтер", 
    goal="Создавать оптимизированные описания товаров под ключевые слова",
    backstory="Профессиональный копирайтер, специализирующийся на e-commerce и SEO",
    verbose=True,
    allow_delegation=False
)

seo_analyst = Agent(
    role="SEO-аналитик",
    goal="Анализировать SEO-метрики и давать рекомендации по улучшению",
    backstory="Аналитик с опытом работы в крупных e-commerce проектах",
    verbose=True,
    allow_delegation=False
)

# Создаем задачи
task1 = Task(
    description="Получить HTML-код страницы по ссылке: https://www.ozon.ru/product/example",
    expected_output="HTML-код страницы товара",
    agent=seo_researcher
)

task2 = Task(
    description="Распарсить HTML-код и извлечь отдельные слова из содержимого страницы",
    expected_output="Список слов, извлечённых из HTML-кода",
    agent=seo_writer
)

task3 = Task(
    description="Проанализировать полученные слова и выбрать наиболее релевантные для SEO",
    expected_output="Список релевантных для SEO ключевых слов",
    agent=seo_analyst
)

task4 = Task(
    description="Сгруппировать выбранные ключевые слова по смыслу и сформировать структуру SEO-ядра",
    expected_output="Структурированное SEO-ядро группами ключевых слов",
    agent=seo_analyst
)

# Создаем команду
crew = Crew(
    agents=[seo_researcher, seo_writer, seo_analyst],
    tasks=[task1, task2, task3, task4],
    verbose=True,
    process=Process.sequential
)

# Запускаем команду
if __name__ == "__main__":
    print("🚀 Запускаем SEO команду...")
    result = crew.kickoff()
    print("\n📊 Результат работы команды:")
    print(result)
