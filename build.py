exec(open('prep.py').read())
import os, subprocess
OUT="."; os.makedirs(OUT,exist_ok=True)
N=len(routes)
# variants table
vc=routes.map(' > '.join).value_counts()
var=pd.DataFrame({'Route':vc.index,'NumberOfCases':vc.values})
var['Share']=(var.NumberOfCases/N).round(4)
var.insert(0,'Variant',['V%d'%(i+1) for i in range(len(var))])
var.to_csv(f'{OUT}/variants.csv',index=False,encoding='utf-8')
# transitions (directly-follows pairs)
pairs=pd.Series([(a,b) for r in routes for a,b in zip(r[:-1],r[1:])]).value_counts()
tr=pd.DataFrame([(a,b) for (a,b) in pairs.index],columns=['SourceActivity','TargetActivity'])
tr.to_csv(f'{OUT}/student_transitions.csv',index=False,encoding='utf-8')
pairs.rename('n').reset_index().to_csv(f'{OUT}/transitions_with_counts.csv',index=False,encoding='utf-8')
# working-hours interval per transition
def wh(a,b):
    tot=0.0; d=a.normalize()
    while d<=b:
        if d.weekday()<5:
            s=max(a,d+pd.Timedelta(hours=9)); e=min(b,d+pd.Timedelta(hours=18))
            if e>s: tot+=(e-s).total_seconds()/3600
        d+=pd.Timedelta(days=1)
    return tot
rows=[]
for pid,x in df.groupby('ProcessInstanceId'):
    n=x.ActivityName.tolist(); ts=x.Timestamp.tolist()
    for i in range(1,len(n)): rows.append((n[i-1],n[i],wh(ts[i-1],ts[i]),(ts[i]-ts[i-1]).total_seconds()/3600))
tm=pd.DataFrame(rows,columns=['a','b','work_h','cal_h']).groupby(['a','b']).agg(n=('work_h','size'),med_work_h=('work_h','median'),p90_work_h=('work_h',lambda s:s.quantile(.9)),med_cal_h=('cal_h','median')).round(2)
tm.to_csv(f'{OUT}/transition_times.csv',encoding='utf-8')
# diagram
short={'Регистрация заявки':'Регистрация заявки','Первичная проверка':'Первичная проверка\n(специалист)','Согласование руководителем':'Согласование\nруководителем','Доработка заявки':'Доработка заявки\n(заявитель)','Проверка бюджета':'Проверка бюджета\n(финансист)','Дополнительное согласование':'Дополнительное\nсогласование\n(директор)','Исполнение закупки':'Исполнение закупки\n(закупщик)','Заявка выполнена':'Заявка выполнена','Заявка отклонена':'Заявка отклонена','Заявка отменена':'Заявка отменена'}
dot=['digraph G{rankdir=LR;labelloc=b;fontsize=12;label="Легенда: зелёный круг — начало, двойной круг — конец (зелёный — успех, красный — отказ/отмена); прямоугольник — действие (в скобках роль); ромб X — исключающее ветвление; пунктир — возврат на доработку; числа — количество экземпляров";fontname="Arial";node[fontname="Arial",shape=box,style="rounded,filled",fillcolor="#eef3fb",color="#4a6fa5"];edge[fontname="Arial",fontsize=10];']
for k,v in short.items():
    extra=''
    if k=='Регистрация заявки': extra=',shape=circle,fillcolor="#d9f0d9",color="#2e7d32"'
    if k=='Заявка выполнена': extra=',shape=doublecircle,fillcolor="#d9f0d9",color="#2e7d32"'
    if k in('Заявка отклонена','Заявка отменена'): extra=',shape=doublecircle,fillcolor="#f8d7d7",color="#b71c1c"'
    dot.append(f'"{k}"[label="{v}"{extra}];')
dot.append('gw1[shape=diamond,label="X",fillcolor="#fff6d6",color="#b8860b"];gw2[shape=diamond,label="X",fillcolor="#fff6d6",color="#b8860b"];gw3[shape=diamond,label="X",fillcolor="#fff6d6",color="#b8860b"];')
E=lambda a,b,l='',st='': dot.append(f'{a}->{b}[label="{l}"{st}];')
Q=lambda s:'"%s"'%s
E(Q('Регистрация заявки'),Q('Первичная проверка'),'1000')
E(Q('Первичная проверка'),'gw1')
E('gw1',Q('Согласование руководителем'),'accept 1 129')
E('gw1',Q('Заявка отклонена'),'reject 45 (только 1-я проверка)',',color="#b71c1c"')
E(Q('Согласование руководителем'),'gw2')
E('gw2',Q('Доработка заявки'),'return 174',',style=dashed')
E('gw2',Q('Заявка отклонена'),'reject 18 (1-я попытка)',',color="#b71c1c"')
E('gw2',Q('Заявка отменена'),'cancel 26 (1-я попытка)',',color="#b71c1c"')
E('gw2',Q('Проверка бюджета'),'accept 911')
E(Q('Доработка заявки'),Q('Первичная проверка'),'174',',style=dashed')
E(Q('Проверка бюджета'),'gw3')
E('gw3',Q('Дополнительное согласование'),'сумма ≥ 150 000: 209')
E('gw3',Q('Исполнение закупки'),'сумма < 150 000: 702')
E(Q('Дополнительное согласование'),Q('Исполнение закупки'),'209')
E(Q('Исполнение закупки'),Q('Заявка выполнена'),'911')
dot.append('}')
open(f'{OUT}/process.dot','w').write('\n'.join(dot))
subprocess.run(['dot','-Tpng','-Gdpi=150',f'{OUT}/process.dot','-o',f'{OUT}/process_scheme.png'],check=True)
subprocess.run(['dot','-Tsvg',f'{OUT}/process.dot','-o',f'{OUT}/process_scheme.svg'],check=True)
print(var.to_string()); print(tr.shape); print(tm.to_string())
