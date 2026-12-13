import os
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, KeepTogether

ROOT=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(ROOT,'СР_5.4_Порівняння_доступу_до_БД.pdf')
SHOT=os.path.join(ROOT,'screenshots','01-results.jpg')
FONT='/Windows/Fonts/times.ttf'; FONT_B='/Windows/Fonts/timesbd.ttf'; FONT_I='/Windows/Fonts/timesi.ttf'
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('TNR',FONT)); pdfmetrics.registerFont(TTFont('TNR-Bold',FONT_B)); pdfmetrics.registerFont(TTFont('TNR-Italic',FONT_I))
black=colors.HexColor('#000000')
styles=getSampleStyleSheet()
cover=ParagraphStyle('Cover',fontName='TNR',fontSize=14,leading=21,alignment=TA_CENTER,textColor=black,spaceAfter=12)
cover_b=ParagraphStyle('CoverB',parent=cover,fontName='TNR-Bold')
h1=ParagraphStyle('H1',fontName='TNR-Bold',fontSize=14,leading=21,alignment=TA_CENTER,textColor=black,spaceBefore=3,spaceAfter=10)
h2=ParagraphStyle('H2',fontName='TNR-Bold',fontSize=14,leading=21,alignment=TA_LEFT,textColor=black,spaceBefore=8,spaceAfter=4)
body=ParagraphStyle('Body',fontName='TNR',fontSize=14,leading=21,alignment=TA_JUSTIFY,textColor=black,firstLineIndent=1.25*cm,spaceAfter=5)
plain=ParagraphStyle('Plain',parent=body,firstLineIndent=0)
code=ParagraphStyle('Code',fontName='Courier',fontSize=12,leading=14.4,alignment=TA_LEFT,textColor=black,leftIndent=0,rightIndent=0,spaceBefore=2,spaceAfter=4)
tabletext=ParagraphStyle('TableText',fontName='TNR',fontSize=11.5,leading=14,alignment=TA_LEFT,textColor=black)
caption=ParagraphStyle('Caption',fontName='TNR',fontSize=14,leading=21,alignment=TA_CENTER,textColor=black,spaceBefore=4,spaceAfter=6)
small=ParagraphStyle('Small',fontName='TNR',fontSize=11.5,leading=15,alignment=TA_LEFT,textColor=black,spaceAfter=2)

def P(text,style=body): return Paragraph(text,style)
def on_page(canvas,doc):
    canvas.saveState(); canvas.setFillColor(black); canvas.setStrokeColor(black)
    if doc.page>1:
        canvas.setFont('TNR',14); canvas.drawString(2*cm,1.15*cm,'СР 5.4 • ТЦР-31')
        canvas.drawRightString(A4[0]-2*cm,1.15*cm,str(doc.page))
    canvas.restoreState()

doc=SimpleDocTemplate(OUT,pagesize=A4,rightMargin=2*cm,leftMargin=2.5*cm,topMargin=2*cm,bottomMargin=2*cm,title='СР 5.4. Порівняння підходів доступу до баз даних у прикладному ПЗ',author='Греца М.О.')
story=[]
story += [Spacer(1,1.2*cm),P('ДЕРЖАВНИЙ УНІВЕРСИТЕТ<br/>ІНФОРМАЦІЙНО-КОМУНІКАЦІЙНИХ ТЕХНОЛОГІЙ',cover_b),Spacer(1,0.3*cm),P('Кафедра інформаційних систем та технологій',cover),Spacer(1,2.0*cm),P('ЗВІТ<br/>З САМОСТІЙНОЇ РОБОТИ № 5.4',cover_b),Spacer(1,0.5*cm),P('«Порівняння підходів доступу до баз даних у прикладному програмному забезпеченні»',cover_b),Spacer(1,1.7*cm),P('з дисципліни<br/>«Технології проектування та адміністрування баз даних та сховищ даних»',cover),Spacer(1,1.2*cm)]
cover_table=Table([[P('Виконав:',cover),P('студент групи ТЦР-31<br/>Греца М.О.',cover)],[P('Перевірила:',cover),P('Гордієнко Катерина Олександрівна',cover)]],colWidths=[4.2*cm,9.8*cm],hAlign='RIGHT')
cover_table.setStyle(TableStyle([('TEXTCOLOR',(0,0),(-1,-1),black),('FONTNAME',(0,0),(-1,-1),'TNR'),('FONTSIZE',(0,0),(-1,-1),14),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
story += [cover_table,Spacer(1,2.2*cm),P('Київ — 2026',cover),PageBreak()]

story += [P('Мета роботи',h1),P('Порівняти прямий доступ до реляційної БД через ADO.NET, MicroORM Dapper та ORM Entity Framework Core. Перевірити три підходи на однаковому параметризованому запиті та зіставити зручність, контроль SQL і типові сфери застосування.'),P('Хід роботи',h1),P('1. Створено локальну SQLite-базу з таблицею Clients. У таблиці збережено п’ять демонстраційних клієнтів із різними країнами; поля: Id, Name, Country, Email. Для всіх трьох реалізацій використано ту саму БД та умову відбору Country = «Україна».'),P('2. SQL-запит для прямого доступу та Dapper:'),P('SELECT Id, Name, Country, Email<br/>FROM Clients<br/>WHERE Country = @Country<br/>ORDER BY Name;',code),P('Параметр передається окремо від тексту запиту. Це зберігає типізовану передачу значень та не потребує конкатенації введених даних у SQL.'),P('3. У ADO.NET створено SqliteCommand, параметр @Country і SqliteDataReader. Зчитування колонок виконується явно, рядок перетворюється на об’єкт ClientRow.'),P('4. У Dapper передано той самий SQL і параметр Country. Метод Query<ClientRow> відображає стовпці результату на властивості/параметри моделі.'),P('5. У EF Core створено модель ClientEntity та DbContext. Вибірку сформовано LINQ-виразом із AsNoTracking, Where, OrderBy і Select. Провайдер генерує SQL-запит для SQLite.'),P('Перевірка результату',h2),P('Кожен метод повернув три записи: Іван Петренко, Марія Шевченко та Олена Коваль. Усі три підходи використали однакову умову та однакове сортування. Час виконання не порівнювався: для коректного бенчмарку потрібні повторні вимірювання на контрольованих обсягах і однаковому стані кешу.'),PageBreak()]

story += [P('Фрагменти реалізації',h1),P('ADO.NET — явна команда та послідовне читання рядків:',plain),P('command.CommandText = Sql;<br/>command.Parameters.Add(parameter);<br/>using var reader = command.ExecuteReader();<br/>while (reader.Read())<br/>&nbsp;&nbsp;rows.Add(new ClientRow(reader.GetInt64(0), reader.GetString(1),<br/>&nbsp;&nbsp;&nbsp;&nbsp;reader.GetString(2), reader.GetString(3)));',code),P('Dapper — SQL лишається під контролем розробника, мапінг виконує бібліотека:',plain),P('return connection.Query&lt;ClientRow&gt;(<br/>&nbsp;&nbsp;Sql, new { Country }).AsList();',code),P('EF Core — запит описано LINQ-операціями над моделлю:',plain),P('return db.Clients.AsNoTracking()<br/>&nbsp;&nbsp;.Where(client =&gt; client.Country == Country)<br/>&nbsp;&nbsp;.OrderBy(client =&gt; client.Name)<br/>&nbsp;&nbsp;.Select(client =&gt; new ClientRow(client.Id, client.Name,<br/>&nbsp;&nbsp;&nbsp;&nbsp;client.Country, client.Email))<br/>&nbsp;&nbsp;.ToList();',code),P('Результат виконання застосунку',h2)]
img=Image(SHOT,width=16.0*cm,height=9.63*cm)
story += [img,P('Рисунок 1 – Однакова вибірка, отримана засобами ADO.NET, Dapper та EF Core',caption),PageBreak()]

story += [P('Порівняння підходів',h1)]
rows=[[P('Критерій',tabletext),P('ADO.NET (прямий API)',tabletext),P('Dapper (MicroORM)',tabletext),P('EF Core (ORM)',tabletext)],
[P('Зручність',tabletext),P('Більше ручного коду: команда, параметри, читач і мапінг.',tabletext),P('Мало коду для запиту та мапінгу; SQL пишеться вручну.',tabletext),P('Модель і LINQ скорочують типову CRUD-роботу; потрібні налаштування моделі та контексту.',tabletext)],
[P('Контроль запиту',tabletext),P('Високий: SQL і спосіб читання визначає розробник.',tabletext),P('Високий: SQL задається явно; Dapper виконує мапінг.',tabletext),P('У LINQ SQL формує провайдер; за потреби доступні сирі SQL-запити.',tabletext)],
[P('Типове застосування',tabletext),P('Низькорівневий контроль, невеликий шар доступу або специфічні сценарії.',tabletext),P('Проєкти, де потрібен контроль SQL і компактний мапінг результатів.',tabletext),P('Прикладні системи з багатьма сутностями, зв’язками, змінами та міграціями.',tabletext)],
[P('Основний компроміс',tabletext),P('Більше коду та відповідальності за мапінг.',tabletext),P('Модель не керує схемою й не замінює SQL.',tabletext),P('Більше абстракцій; згенерований запит варто перевіряти для складних вибірок.',tabletext)]]
t=Table(rows,colWidths=[2.5*cm,4.5*cm,4.5*cm,5.2*cm],repeatRows=1,hAlign='LEFT')
t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.5,black),('TEXTCOLOR',(0,0),(-1,-1),black),('FONTNAME',(0,0),(-1,-1),'TNR'),('FONTSIZE',(0,0),(-1,-1),11.5),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
story += [t,Spacer(1,10),P('Висновки',h2),P('На тестовій базі перевірено пряме звернення через ADO.NET, MicroORM Dapper та ORM EF Core. Усі реалізації повернули однакові три записи за тим самим параметром. ADO.NET надає найбільше контролю ціною ручного коду; Dapper зберігає явний SQL і скорочує мапінг; EF Core дає модель та LINQ, спрощуючи типові операції з даними. Вибір залежить від потрібного рівня контролю SQL, складності моделі й обсягу стандартної CRUD-логіки.'),P('Джерела',h2),P('1. Microsoft Learn. ADO.NET: Retrieving Data Using a DataReader. https://learn.microsoft.com/en-us/dotnet/framework/data/adonet/retrieving-data-using-a-datareader',small),P('2. Microsoft Learn. Configuring Parameters and Parameter Data Types. https://learn.microsoft.com/en-us/dotnet/framework/data/adonet/configuring-parameters-and-parameter-data-types',small),P('3. Dapper. Офіційна документація та приклади використання. https://github.com/DapperLib/Dapper/blob/main/Readme.md',small),P('4. Microsoft Learn. Tracking vs. No-Tracking Queries. https://learn.microsoft.com/en-us/ef/core/querying/tracking',small),P('5. Microsoft Learn. Efficient Querying. https://learn.microsoft.com/en-us/ef/core/performance/efficient-querying',small)]

doc.build(story,onFirstPage=on_page,onLaterPages=on_page)
print(OUT)





