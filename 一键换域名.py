#!/usr/bin/env python3
# 用法：python3 一键换域名.py https://你的托管地址
import sys,glob,json,os
if len(sys.argv)<2:
    print('用法: python3 一键换域名.py https://你的托管地址'); sys.exit(1)
base=sys.argv[1].rstrip('/')
for p in glob.glob('sub_*.json'):
    s=json.load(open(p,encoding='utf-8'))
    for x in s.get('sites',[]):
        x['api']=x['api'].replace('https://REPLACE_WITH_YOUR_HOST',base)
    json.dump(s,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
    print('已更新',p,'共',len(s['sites']),'个源 ->',base)
