import sys,datetime,json
sys.path[:0]=[sys.argv[1]+"/proto/scripts"]; sys.dont_write_bytecode=True
import openpyxl, officemd
T=[(0.0333,'0.0"%"'),(3.33,'0.0"%"'),(3.33,'0.0\\%'),(5,'General" km"'),(5,'General;-General'),(-5,'General;[Red]-General'),(5,'General;-General;0'),(12.5,'General"%"'),(1234567,'#,##0,'),(1234567,'#,##0.0,,"M"'),(1234567,'0.00E+00'),(1234567,'##0.0E+0'),(0.5,'# ?/?'),(1.75,'# ??/??'),
(0.75,'[h]:mm'),(1.5,'[h]:mm:ss'),(0.5,'h:mm AM/PM'),(44197.5,'dd/mm/yyyy hh:mm'),(5,';;;'),(5,'"abc"'),(0,'0;-0;"-"'),(0,'0.0;-0.0;;@'),(-3,'0;(0)'),(-0.4,'0'),(-0.4,'#,##0;(#,##0)'),(1234.5,'[$€-407] #,##0.00'),(1234.5,'#,##0.00\\ [$€-1]'),(1234.5,'#,##0.00 "руб."'),
(5,'[>100]0.0;0'),(150,'[>100]0.0;0'),(5,'[=1]"да";[=0]"нет";0'),(1,'[=1]"да";[=0]"нет";0'),(5551234567,'(000) 000-0000'),(5551234,'000-0000'),(123456789,'000-00-0000'),(12,'00000'),(0.123456,'0.0###'),(3,'0.0##'),(3,'0.##'),(0.5,'.00'),(0.5,'#.##'),(12345.678,'# ##0.00'),(1234.5,'#,##0.00_);[Red](#,##0.00)'),
(2.5,'0'),(1.005,'0.00'),(0.285,'0%'),(1e20,'0'),(123456789012,'General'),(0.1234567890123,'General'),(1e-7,'General'),(12345678.9,'0.0,'),(1,'"Q"0'),(7,'0"."0'),(20201231,'0000\\-00\\-00'),(5,'0 "°C"'),(-5,'0.0%;[Red]-0.0%'),(-0.05,'0.0%;[Red]0.0%'),(12,'@'),(3,'?0.0'),(3,'0.0?'),(1234.56,'$#,##0.00;($#,##0.00)'),(-1234.56,'$#,##0.00;($#,##0.00)'),(41000,'mmm-yy'),(41000,'yyyy'),(41000,'[$-409]d-mmm-yy;@'),(41000,'"FY"yyyy'),(0.25,'mm:ss'),(True,'General'),(1000,'0.0,"k"'),(12,'0"h"'),(12,'0"m"'),(12,'0.0 "days"')]
wb=openpyxl.Workbook(); ws=wb.active; ws.title="S"
for i,(v,f) in enumerate(T,1):
    ws.cell(i,1,v).number_format=f
    ws.cell(i,2,"x")
p=sys.argv[1]+"/check/odd/odd.xlsx"
if len(sys.argv)<3: wb.save(p); sys.exit()
import csv
lo=list(csv.reader(open(sys.argv[2],encoding="utf8",newline=""),delimiter="|"))
w2=openpyxl.load_workbook(p,read_only=True,data_only=True)
for (v,f),l,r in zip(T,lo,w2.active.iter_rows()):
    c=r[0]
    try: s=officemd.shown(c.value,c.number_format)
    except Exception as e: s="CRASH "+repr(e)
    a=l[0].strip(); print("  " if a==s else "!!",repr(v),"|",f,"| LO",repr(a),"| proto",repr(s),"| ours",str(c.value))
