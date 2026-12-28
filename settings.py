import json
from pathlib import Path
SETTINGS=Path(__file__).resolve().parent/'look.json'
CUTS=[
    (0,'序 · 青海波'),(322,'竹影与月'),(557,'月光爆发'),(628,'字标转场'),
    (699,'白带与五边形'),(1255,'彩虹扫环'),(1284,'蓝盘穿行'),(1448,'转盘漂移'),
    (1730,'回到中心'),(1884,'方框字标'),(1957,'彩色光球 A'),(2216,'金色闪切'),
    (2254,'彩色光球 B'),(2517,'光柱与星芒'),(2589,'字母入场'),(2624,'赤色星盘 I'),
    (2894,'赤色星盘 II'),(3177,'赤色星盘 III'),(3507,'彩色光球再现 A'),
    (3766,'金色闪切再现'),(3804,'彩色光球再现 B'),(4069,'星芒收束'),(4179,'尾标与署名')]
CUTS=[(i*2,s) for i,s in CUTS]
DEFAULTS=dict(bloom=1.,rings=1.,particles=1.,angle=0.,radius=1.,size=1.,spread=1.,red=1.,green=1.,blue=1.)
def read_settings():
    cfg=json.loads(SETTINGS.read_text('utf8')) if SETTINGS.exists() else {}
    return {str(n):{**DEFAULTS,**cfg.get(str(n),{})} for n,_ in CUTS}
def save_settings(cfg):
    SETTINGS.write_text(json.dumps(cfg,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def shot_index(f):return max(i for i,(n,_) in enumerate(CUTS) if n<=f)
def shot_end(i):return CUTS[i+1][0] if i+1<len(CUTS) else 8762
if __name__=='__main__':save_settings(read_settings())
