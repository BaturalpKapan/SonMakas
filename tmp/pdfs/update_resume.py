from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from pypdf import PdfReader,PdfWriter
R=Path.cwd();tmp=R/'tmp/pdfs';out=R/'output/pdf/RESUME_CBK_SonMakas.pdf'
pdfmetrics.registerFont(TTFont('Calibri','C:/Windows/Fonts/calibri.ttf'))
pdfmetrics.registerFont(TTFont('Calibri-Bold','C:/Windows/Fonts/calibrib.ttf'))
pdfmetrics.registerFontFamily('Calibri',normal='Calibri',bold='Calibri-Bold')
c=canvas.Canvas(str(tmp/'second.pdf'),pagesize=(612,792));c.setTitle('Celil Baturalp Kapan - Resume')
y=728
style=ParagraphStyle('Body',fontName='Calibri',fontSize=10,leading=12.5)
def line(text,x=54,width=504):
 global y
 p=Paragraph(text,style);w,h=p.wrap(width,1000);p.drawOn(c,x,y-h+10);y-=h

def section(text):
 global y
 c.setFont('Calibri-Bold',11);c.drawString(54,y,text);c.setLineWidth(.5);c.line(53,y-4,559,y-4);y-=18

def project(title,bullets):
 global y
 line(title)
 for b in bullets:
  c.setFillColorRGB(0,0,0);c.rect(63,y+2,2,2,fill=1,stroke=0);line(b,72,486)
 y-=9
section('PROJECTS (CONTINUED)')
project('2D Mobile Game',[
'Platform game with a bit of different movement mechanics.',
'Developed with UNITY.',
'Currently under development'])
project('2D Blast Game',[
'Developed two different blast games.',
'Implemented special items such as rocket and TNT.',
'Added a shuffle mechanic for situations where no blast move is possible.',
'Used particles and visual effects along with animations to enhance the gameplay experience.',
'Developed using Object-Oriented Programming (OOP) principles.'])
project('Escape Room - 3D Puzzle Game',[
'Developed a four-room escape game in Unreal Engine using only Blueprints.',
'Built key collection and animated door mechanics to control progression between rooms.',
'Created a button-sequence puzzle that tracks player input and checks the required order.',
'Implemented a fuse-matching puzzle with socket placement and an interactive lever.',
'Built a laser-routing puzzle with movable mirrors, recursive reflections, and pooled beam components.',
'Added visual interaction feedback, room completion checks, and an animated victory screen.'])
project('Son Makas - 3D Railway Puzzle Game (In Development)',[
'Developing a single-player railway puzzle game in Unreal Engine 5.8 using only C++.',
'Implemented spline-based train movement, track switching, and signal-controlled braking and departure.',
'Built timed route-choice QTEs with slow motion, countdown UI, and timeout-based failure conditions.',
'Integrated Level Sequences into QTEs, binding cinematic feedback to the active track switch at runtime.',
'Designed reusable Actor Components for train detection, switch interactions, and route information.'])
y-=5
section('ACTIVITIES')
c.setFont('Calibri',10);c.drawRightString(504,y,'2023 - June 2024')
line('<b>Koç University IEEE Club, Board</b> Member, Istanbul',width=360)
c.rect(63,y+2,2,2,fill=1,stroke=0);line('Working actively in the organization on a variety of events',72,486)
y-=12
section('SKILLS')
line('<b>Languages</b> &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Fluent in English')
line('<b>Computer-Related</b> &nbsp;&nbsp;&nbsp;&nbsp; Proficient user of MS Office Programs,')
line('<b>Programming Languages</b> &nbsp; Python, Assembly, C, C++, C#, Scheme, Java, MySQL, SQL, DjangoNinja Library, Swift, Unity')
y-=8
section('INTERESTS')
line('Licensed Basketball Player (2014-2016), Swimmer (more than 10 years), chess, Mobile Games, Online Games, Football')
y-=8
section('REFERENCES')
line('Bartu Celasun (+0539 332 75 75)')
line('Sinancan Sevinç (+90 553 415 07 91)')
line('Fatih Nar: fnar@redhat.com')
assert y>35,y
c.save()
w=PdfWriter();original=PdfReader('C:/Users/TR/Desktop/RESUME_CBK_EscapeRoom_CSharp.pdf');w.add_page(original.pages[0]);w.add_page(PdfReader(tmp/'second.pdf').pages[0]);w.add_metadata({'/Title':'Celil Baturalp Kapan - Resume','/Author':'Celil Baturalp Kapan'})
with out.open('wb') as f:w.write(f)
print('OUTPUT',out,'bottom',y)

