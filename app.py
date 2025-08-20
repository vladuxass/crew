from flask import Flask, render_template, request, jsonify, send_file
from crewai import Agent, Task, Crew, Process
import os
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup
import re
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import io
from datetime import datetime

load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

app = Flask(__name__)

def create_seo_crew(url, keywords):
    """Создает SEO команду для анализа"""
    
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
        description=f"Проанализируй URL: {url} и определи основные характеристики товара/услуги",
        expected_output="Описание товара и его основные характеристики",
        agent=seo_researcher
    )

    task2 = Task(
        description=f"На основе URL {url} и ключевых слов {keywords} создай SEO-оптимизированное описание",
        expected_output="SEO-оптимизированное описание товара с ключевыми словами",
        agent=seo_writer
    )

    task3 = Task(
        description=f"Проанализируй ключевые слова {keywords} и дай рекомендации по их использованию",
        expected_output="Анализ ключевых слов и рекомендации по SEO",
        agent=seo_analyst
    )

    task4 = Task(
        description=f"Создай структурированное SEO-ядро для URL {url} с ключевыми словами {keywords}",
        expected_output="Структурированное SEO-ядро с группами ключевых слов",
        agent=seo_analyst
    )

    # Создаем команду
    crew = Crew(
        agents=[seo_researcher, seo_writer, seo_analyst],
        tasks=[task1, task2, task3, task4],
        verbose=True,
        process=Process.sequential
    )

    return crew

def create_pdf_report(result, url, keywords):
    """Создает PDF отчет"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    
    # Создаем стили
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1,  # Центрирование
        textColor=colors.darkblue
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
        spaceBefore=20,
        textColor=colors.darkblue
    )
    
    normal_style = styles['Normal']
    
    # Содержимое документа
    story = []
    
    # Заголовок
    story.append(Paragraph("SEO CrewAI - Анализ товара", title_style))
    story.append(Spacer(1, 20))
    
    # Информация об анализе
    story.append(Paragraph(f"<b>URL товара:</b> {url}", normal_style))
    story.append(Paragraph(f"<b>Ключевые слова:</b> {keywords}", normal_style))
    story.append(Paragraph(f"<b>Дата анализа:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}", normal_style))
    story.append(Spacer(1, 20))
    
    # Результат анализа
    story.append(Paragraph("Результаты SEO анализа:", heading_style))
    
    # Разбиваем результат на параграфы
    lines = result.split('\n')
    for line in lines:
        line = line.strip()
        if line:
            if line.startswith('###'):
                # Подзаголовок
                story.append(Paragraph(line.replace('###', '').strip(), heading_style))
            elif line.startswith('**') and line.endswith('**'):
                # Жирный текст
                story.append(Paragraph(line, normal_style))
            else:
                # Обычный текст
                story.append(Paragraph(line, normal_style))
            story.append(Spacer(1, 6))
    
    # Строим документ
    doc.build(story)
    buffer.seek(0)
    return buffer

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        url = data.get('url', '')
        keywords = data.get('keywords', '')
        
        if not url or not keywords:
            return jsonify({'error': 'URL и ключевые слова обязательны'}), 400
        
        # Создаем и запускаем SEO команду
        crew = create_seo_crew(url, keywords)
        result = crew.kickoff()
        
        # Преобразуем результат в строку
        result_str = str(result)
        
        return jsonify({
            'success': True,
            'result': result_str,
            'url': url,
            'keywords': keywords
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/export-pdf', methods=['POST'])
def export_pdf():
    try:
        data = request.get_json()
        result = data.get('result', '')
        url = data.get('url', '')
        keywords = data.get('keywords', '')
        
        # Создаем PDF
        pdf_buffer = create_pdf_report(result, url, keywords)
        
        # Отправляем файл
        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name=f'seo_analysis_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
            mimetype='application/pdf'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    return jsonify({'status': 'OK', 'message': 'SEO CrewAI работает!'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
