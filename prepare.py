import argparse,pandas as pd
from app import sentences
p=argparse.ArgumentParser();p.add_argument('csv');p.add_argument('--source',required=True);p.add_argument('--target',required=True);a=p.parse_args()
df=pd.read_csv(a.csv)[[a.source,a.target]].dropna().astype(str);df.columns=['source','target'];df=df.apply(lambda c:c.str.strip());df=df[(df.source!='')&(df.target!='')].drop_duplicates();df['source_sentences']=df.source.map(sentences);df['target_sentences']=df.target.map(sentences);df.to_csv('prepared.csv',index=False);print(len(df),'pairs prepared')
