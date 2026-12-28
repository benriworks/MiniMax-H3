"""Shared locations. No API calls, no configuration in the host Blender profile."""
import os, sys, json, hashlib
from pathlib import Path
SRC=Path(__file__).resolve().parent
ROOT=Path(os.environ['HAI_ROOT'])
HOME=Path.home()
ASSETS=Path(os.environ.get('HAI_ASSETS',HOME/'Documents/BlenderAssets'))
REPO=Path(os.environ['HAI_REPO'])
PROJECT='CONTENT_20261112_hooded_rooftop_landing'
MEDIA=REPO/'outputs/content-projects'/PROJECT
ORIG=MEDIA/'review/full-179s-v08-lastwords'
MASTER=ORIG/'haino-machi-full-179s-v08-lastwords-score.mp4'
SOURCE=ROOT/'source'
# ROOT is the existing E: production. New revisions go to versioned physical
# folders. A render already in progress retains the old per-revision location.
STORE=Path(os.environ.get('HAI_PROJECT','E:/CodexMedia/Projects/HainoMachi_CG_20261227'))
VERSION=os.environ.get('HAI_VERSION','v001')
if not STORE.is_dir():raise FileNotFoundError('HAI_PROJECT is not mounted: '+str(STORE))
if not VERSION.startswith('v') or not VERSION[1:].isdigit():raise ValueError(VERSION)
class Editions:
    def __init__(self,section,legacy):
        self.base=STORE/section/VERSION
        self.legacy=ROOT/legacy
    def __truediv__(self,name):
        if not isinstance(name,str) or name in ('','.','..') or Path(name).name!=name:raise ValueError(name)
        old=self.legacy/name
        new=self.base/name
        if old.is_dir() and new.exists():raise RuntimeError('Two locations for '+name)
        return old if old.is_dir() else new
FRAMES=Editions('Frames','frames')
BLENDER=os.environ['HAI_BLENDER']
REF=ROOT/'ref'
BUILD=Editions('Blender','build')
DAILY=Editions('Renders','dailies')
DST=STORE/'Exports'/VERSION
CACHE=STORE/'Cache'/VERSION
labels=[
'屋上を跳ぶ','一人称の着地','立ち上がる','フードを外す',
'扉が開く','防毒マスクの部隊','凪の視線','銃口の向こう',
'室外機の陰の荷物','走る足と火花','決死の跳躍','開傘',
'3日前のアーケード','排水口','倒れる人々','非常階段',
'路地の異変','追われる会社員','臨時ニュース','市境封鎖',
'隔離施設へ','スマートフォン','捜索灯','煙の出どころ',
'現在の浄水場','配管の廊下','ポンプ室','科学者',
'目に映る光','スイッチ','水しぶき','発砲',
'最期の言葉・引き','最期の言葉・寄り','凪の涙','閉まる扉']
def limits(n):
    start=120*(n-1)-(24 if n>33 else 0)
    return start,start+(96 if n==33 else 120)
def sha(file):
    with open(file,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def jput(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def jget(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
