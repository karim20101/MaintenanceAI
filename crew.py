from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai_tools import TXTSearchTool
import os
from .tools.custom_tool import RagTool


@CrewBase
class Maintainance():
    """Main Factory Maintenance Crew"""
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    def __init__(self) -> None:
        # 1. تحديد مسار فولدر الـ rag بتاعك
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.rag_folder_path = os.path.join(current_dir, 'RAG')

        # 2. إنشاء أداة الـ RAG الرسمية
        # الأداة دي بتدخل الفولدر وبتعمل الخصم والـ Chunks والـ ChromaDB أوتوماتيك
        self.rag_tool = TXTSearchTool(txt=self.rag_folder_path)
    # ---------------------------------------------------------
    # 1. الـ Agents
    # ---------------------------------------------------------
    @agent
    def analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config['analyzer'],
            tools=[RagTool()],
            verbose=True
        )

    @agent
    def Assistant_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['Assistant_agent'],
            tools=[RagTool()],
            verbose=True
        )


   # ---------------------------------------------------------
    # 2. الـ Tasks
    # ---------------------------------------------------------
    @task
    def analyst_task(self) -> Task:
        return Task(
            config=self.tasks_config['analyst_task'],
            agent=self.analyzer() # ربط صريح هنا
        )

    @task
    def Assistant_task(self) -> Task:
        return Task(
            config=self.tasks_config['Assistant_task'],
            agent=self.Assistant_agent() # ربط صريح هنا بيمنع الـ ValidationError
        )

    # ---------------------------------------------------------
    # 3. الـ Crews
    # ---------------------------------------------------------
    @crew
    def main_maintenance_crew(self) -> Crew:
        """الكرو الأول: الخاص بتحليل بيانات الحساسات"""
        return Crew(
            agents=[self.analyzer()], 
            tasks=[self.analyst_task()], 
            process=Process.sequential,
            verbose=True,
        )

    @crew
    def chatbot_assistant_crew(self) -> Crew:
        """الكرو الثاني: الخاص بالشات بوت والمساعد الفني"""
        return Crew(
            agents=[self.Assistant_agent()], 
            tasks=[self.Assistant_task()],
            process=Process.sequential,
            verbose=True,
        )