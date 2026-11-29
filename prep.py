import pandas as pd, numpy as np
df=pd.read_csv('students_1.csv',encoding='utf-8-sig',dtype=str)
df['EventIndex']=df.EventIndex.astype(int); df['Amount']=df.Amount.astype(float)
df=df.sort_values(['ProcessInstanceId','EventIndex']).reset_index(drop=True)
df['Timestamp']=pd.to_datetime(df.Timestamp)
g=df.groupby('ProcessInstanceId')
routes=g.ActivityName.agg(list)
res=g.apply(lambda x: list(zip(x.ActivityName,x.Result.fillna(''))))
amt=g.Amount.first()
