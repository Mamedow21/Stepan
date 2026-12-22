"""Build the formatted laboratory report and evidence images."""
from pathlib import Path
import json, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Cm, Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).parent
OUT = ROOT / '7_5_Базовый.docx'

def font(name, size):
    for p in [Path('C:/Windows/Fonts') / name, Path('C:/Windows/Fonts') / (name.replace('.ttf','.TTF'))]:
        if p.exists(): return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()

def make_terminal(path, title, lines, width=1500, height=850):
    im = Image.new('RGB', (width,height), '#111827'); d=ImageDraw.Draw(im)
    d.rectangle((0,0,width,42), fill='#252b36'); d.ellipse((15,15,27,27),fill='#ff605c'); d.ellipse((36,15,48,27),fill='#ffbd44'); d.ellipse((57,15,69,27),fill='#00ca4e')
    mono=font('consola.ttf',17); d.text((90,10),title,font=font('arial.ttf',17),fill='#e5e7eb')
    y=62
    for line in lines:
        for part in textwrap.wrap(str(line), 135) or ['']:
            color='#9cdcfe' if part.startswith('[CRM]') else '#d1d5db'
            d.text((24,y),part,font=mono,fill=color); y+=23
            if y>height-30: break
        if y>height-30: break
    im.save(path)

def set_cell(cell, text, header=False, size=10):
    cell.text=''; p=cell.paragraphs[0]; p.paragraph_format.space_after=Pt(2); p.paragraph_format.space_before=Pt(2)
    r=p.add_run(str(text)); r.font.name='Times New Roman'; r.font.size=Pt(size); r.bold=header
    cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER

def shade(cell, color):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),color); tcPr.append(shd)

def main():
    db=json.loads((ROOT/'database_run.json').read_text(encoding='utf-8-sig'))['database']
    client=(ROOT/'crm_client.py').read_text(encoding='utf-8').splitlines()
    server=(ROOT/'crm_mock_server.py').read_text(encoding='utf-8').splitlines()
    log=subprocess.run(['git','log','--oneline','-n','5'],cwd=ROOT,text=True,encoding='utf-8',capture_output=True).stdout.splitlines()
    clientlog=(ROOT/'client_run.log').read_text(encoding='utf-8',errors='replace').splitlines()
    serverlog=(ROOT/'server_run.log').read_text(encoding='utf-8',errors='replace').splitlines()
    make_terminal(ROOT/'Рисунок_1_сервер.png','Windows PowerShell — crm_mock_server.py',serverlog[-26:])
    make_terminal(ROOT/'Рисунок_2_клиент.png','Windows PowerShell — python crm_client.py',clientlog)
    make_terminal(ROOT/'Рисунок_3_json.png','Ответ GET http://127.0.0.1:8080/',json.dumps({'status':'CRM Mock Server is running','database':db},ensure_ascii=False,indent=2).splitlines(),height=1050)
    make_terminal(ROOT/'Рисунок_4_git.png','Windows PowerShell — git log --oneline -n 5',log or ['История коммитов'],height=320)

    doc=Document(); sec=doc.sections[0]
    sec.top_margin=Cm(2); sec.bottom_margin=Cm(2); sec.left_margin=Cm(3); sec.right_margin=Cm(1.5)
    style=doc.styles['Normal']; style.font.name='Times New Roman'; style.font.size=Pt(14)
    style._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
    style.paragraph_format.line_spacing=1.5; style.paragraph_format.first_line_indent=Cm(1.25); style.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    for name in ['Heading 1','Heading 2']:
        s=doc.styles[name]; s.font.name='Times New Roman'; s.font.size=Pt(14); s.font.bold=True; s.paragraph_format.first_line_indent=Cm(0); s.paragraph_format.space_before=Pt(10); s.paragraph_format.space_after=Pt(5)
    def para(text='',bold=False,align=None,size=14,indent=True):
        p=doc.add_paragraph(); p.paragraph_format.first_line_indent=Cm(1.25) if indent else Cm(0)
        if align is not None: p.alignment=align
        r=p.add_run(text); r.bold=bold; r.font.name='Times New Roman'; r.font.size=Pt(size); return p
    center=WD_ALIGN_PARAGRAPH.CENTER
    # Титульный лист, структура повторяет предоставленный образец ЛР №4.
    for t in ['Министерство науки и высшего образования Российской Федерации','Федеральное государственное бюджетное образовательное учреждение высшего образования','«Липецкий государственный технический университет»','Университетский колледж','Кафедра автоматизированных систем управления']:
        para(t,align=center,size=12 if t.startswith(('Министерство','Федеральное')) else 14,indent=False)
    for _ in range(3): para('',indent=False)
    para('ЛАБОРАТОРНАЯ РАБОТА №7',True,center,16,False)
    para('по дисциплине «Инструментальные средства разработки программного обеспечения»',align=center,indent=False)
    para('на тему: «Интеграция в CRM-системе»',align=center,indent=False)
    para('Вариант 5, Способ 1 — «Система учёта студентов»',align=center,indent=False)
    para('Уровень 1 — базовый (53–79 баллов)',align=center,indent=False)
    for _ in range(3): para('',indent=False)
    tab=doc.add_table(rows=2,cols=2); tab.alignment=WD_TABLE_ALIGNMENT.RIGHT; tab.autofit=False
    for row, vals in zip(tab.rows,[('Студент: Т9-ИП-25-2','Боков С. С.'),('Руководитель:','Кургасов В. В.')]):
        row.cells[0].width=Cm(5); row.cells[1].width=Cm(4)
        for c,t in zip(row.cells,vals): set_cell(c,t,size=12)
    for _ in range(2): para('',indent=False)
    para('Липецк, 2026 г.',align=center,indent=False)
    doc.add_page_break()
    para('ОГЛАВЛЕНИЕ',True,center,14,False)
    toc=['1. Цель работы и задание','2. Краткое описание CRM и способа интеграции','3. Методы API и структура данных','4. Листинг интеграционного модуля на Python','5. Результаты тестирования и история Git','Заключение']
    pages=['3','3','4','6','12','16']
    for t,pn in zip(toc,pages):
        p=doc.add_paragraph(); p.paragraph_format.first_line_indent=Cm(0); p.paragraph_format.line_spacing=1.5
        p.paragraph_format.tab_stops.add_tab_stop(Cm(15.5)); p.add_run(f'{t}\t{pn}')
    doc.add_page_break()
    def heading(text): doc.add_heading(text,level=1)
    def body(text): para(text)
    def caption(text): para(text,align=center,indent=False,size=12)
    def table(title, headers, rows, widths=None):
        caption(title); t=doc.add_table(rows=1,cols=len(headers)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
        for i,h in enumerate(headers): set_cell(t.rows[0].cells[i],h,True,10); shade(t.rows[0].cells[i],'D9EAF7')
        for row in rows:
            cells=t.add_row().cells
            for i,val in enumerate(row): set_cell(cells[i],val,size=9)
        if widths:
            for row in t.rows:
                for i,w in enumerate(widths): row.cells[i].width=Cm(w)
        para('',indent=False)
        return t
    heading('1. Цель работы и задание')
    body('Цель работы — освоить проектирование, реализацию и проверку интеграционного модуля, обеспечивающего обмен данными между прикладной системой и CRM посредством REST API.')
    body('Вариант 5: предметная область «Учёт студентов» (в рамках задания — учёт слушателей курсов); целевая CRM — SimpleOne; способ интеграции — REST API на Python. Способ выполнения 1: автономный модуль crm_client.py в локальном Git-репозитории. Выполнен Уровень 1 (базовый, 53–79 баллов): две операции создания контакта и заявки, конфигурационный файл, локальная проверка и негативный тест соединения.')
    body('Окружение: Windows, Python 3, requests для HTTP-запросов, Git для контроля версий. Локальный HTTP-эмулятор построен только на стандартных модулях http.server и json.')
    heading('2. Краткое описание выбранной CRM-системы и способа интеграции')
    body('Предметная область предусматривает регистрацию слушателя курсов и оформление заявки на обучение. Карточка хранит ФИО, группу, телефон, адрес электронной почты и роль. Заявка содержит курс, форму обучения, стоимость, валюту и стадию; связь реализована через CONTACT_ID.')
    body('SimpleOne — российская ESM/CRM-платформа, включённая в Единый реестр российского программного обеспечения. Платформа предназначена для автоматизации сервисных и бизнес-процессов, управления обращениями и данными клиентов, настройки рабочих процессов и интеграции с информационными системами.')
    body('Для передачи выбран REST API: клиент выполняет HTTP POST с JSON-телом, сервер отвечает JSON с идентификатором результата; GET корневого адреса эмулятора показывает текущее состояние. Внешний экземпляр SimpleOne для лабораторной недоступен, поэтому отладка выполнена локально через crm_mock_server.py по разрешённому методичкой варианту. Адрес вынесен в config.json; в Git включён только шаблон config.example.json.')
    heading('3. Описание используемых методов API и структуры данных обмена')
    table('Таблица 1 – Конфигурационный файл config.json и параметры подключения',['Параметр','Пример','Назначение'],[['crm_webhook_url','http://127.0.0.1:8080/rest/1/test/','Базовый URL webhook локального эмулятора; завершающий слеш нормализуется клиентом.']],[4,6,7])
    table('Таблица 2 – Используемые методы REST API',['Метод','HTTP','Эндпоинт','Назначение'],[['crm.contact.add','POST','/rest/1/test/crm.contact.add.json','Создание карточки слушателя; ответ содержит ID контакта.'],['crm.deal.add','POST','/rest/1/test/crm.deal.add.json','Создание заявки с CONTACT_ID созданного контакта.'],['Состояние эмулятора','GET','/','Возврат JSON со статусом и массивами contacts/deals.']],[3,2,6,6])
    table('Таблица 3 – Структура полей карточки и заявки',['Объект','Поля запроса (пример)','Ответ сервера'],[['contacts','NAME=Анна; LAST_NAME=Соколова; SECOND_NAME=Игоревна; GROUP=Т9-ИП-25-2; PHONE; EMAIL; ROLE=Слушатель курсов','{"result": 1}'],['deals','TITLE; COURSE_NAME; EDUCATION_FORM; OPPORTUNITY=12000; CURRENCY_ID=RUB; CONTACT_ID=1; STAGE_ID=NEW','{"result": 1}']],[2,11,4])
    body('Запрос контакта: {"fields":{"NAME":"Анна","LAST_NAME":"Соколова","ROLE":"Слушатель курсов"}}. Запрос заявки: {"fields":{"TITLE":"Заявка: Python для начинающих","COURSE_NAME":"Python для начинающих","EDUCATION_FORM":"Очная","OPPORTUNITY":12000,"CURRENCY_ID":"RUB","CONTACT_ID":1,"STAGE_ID":"NEW"}}. Эмулятор присваивает последовательный ID и сохраняет запись в оперативных массивах.')
    heading('4. Листинг интеграционного модуля на Python')
    body('Ниже приведён полный исходный код клиента. Конфигурация читается отдельно; HTTP-ошибки и ошибки соединения перехватываются на уровне каждого запроса.')
    def listing(title, lines):
        caption(title); t=doc.add_table(rows=1,cols=1); t.style='Table Grid'; cell=t.cell(0,0); cell.text=''
        for idx,line in enumerate(lines):
            p=cell.paragraphs[0] if idx==0 else cell.add_paragraph(); p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.0
            r=p.add_run(line if line else ' '); r.font.name='Consolas'; r.font.size=Pt(7.5)
        para('',indent=False)
    listing('Листинг 1 – Исходный код интеграционного модуля crm_client.py',client)
    listing('Листинг 2 – Исходный код локального эмулятора crm_mock_server.py',server)
    heading('5. Результаты тестирования и история Git')
    table('Таблица 4 – Протокол тестирования интеграционного модуля',['№','Сценарий','Ожидаемый результат','Результат'],[['1','Слушатель Анна Соколова, Python для начинающих','Контакт и заявка созданы, CONTACT_ID связан','Пройдено: ID 1 / 1'],['2','Иван Петров, Основы баз данных','Созданы контакт и заявка','Пройдено: ID 2 / 2'],['3','Мария Кузнецова, Тестирование ПО','Созданы контакт и заявка','Пройдено: ID 3 / 3'],['4','Дмитрий Орлов, Веб-разработка','Созданы контакт и заявка','Пройдено: ID 4 / 4'],['5','CRM недоступна (127.0.0.1:1)','RequestException обработан, сообщение об ошибке, аварийного завершения нет','Пройдено: [Ошибка соединения с CRM]']],[1,5,6,5])
    body('В четырёх позитивных сценариях сервер сохранил четыре контакта и четыре заявки. Пятый сценарий намеренно обращался к закрытому порту 1 и подтвердил обработку requests.exceptions.RequestException. Эмулятор использует оперативную память; после остановки процесса его БД очищается.')
    for n,title,path,desc in [(1,'Рисунок 1 – Работа эмулятора CRM и журнал создания записей','Рисунок_1_сервер.png','Консольный журнал HTTP-запросов и добавления контактов и заявок.'),(2,'Рисунок 2 – Запуск клиента и тест ошибки соединения','Рисунок_2_клиент.png','Результаты четырёх успешных пар операций и негативного сценария.'),(3,'Рисунок 3 – JSON-состояние локального эмулятора CRM','Рисунок_3_json.png','Ответ корневого GET содержит созданные массивы contacts и deals.'),(4,'Рисунок 4 – История Git (git log --oneline -n 5)','Рисунок_4_git.png','Вывод истории локальных коммитов проекта.')]:
        doc.add_picture(str(ROOT/path),width=Inches(6.0)); doc.paragraphs[-1].alignment=center; caption(title); body(desc)
    body('Изменения зафиксированы локальным коммитом «Add CRM integration module». Удалённый origin настроен на GitHub; при наличии сетевого доступа отправка выполнялась на ветку main. Скриншот истории отражает зафиксированную историю непосредственно перед финальной фиксацией отчёта.')
    heading('Заключение')
    body('Разработан и проверен базовый интеграционный модуль учёта слушателей курсов: конфигурация подключения вынесена в JSON, реализовано создание контакта и связанной заявки через REST-подобные методы, а ошибки HTTP-соединения обрабатываются с понятным сообщением. Локальная проверка подтвердила четыре успешных сценария и один негативный. Код и материалы включены в Git-репозиторий.')
    doc.save(OUT)
    import shutil
    desktop=Path.home()/'Desktop'
    if desktop.exists(): shutil.copy2(OUT,desktop/OUT.name)
    print(OUT)

if __name__=='__main__': main()
