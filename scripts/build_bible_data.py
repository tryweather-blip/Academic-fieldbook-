"""Deterministic, offline data preparation. No application code copied from audited apps."""
from pathlib import Path
from lxml import etree,html as LH
import json,re,html,collections,hashlib,zipfile
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'research';OUT=ROOT/'bible-data';OUT.mkdir(exist_ok=True)
def jwrite(path,d):path.parent.mkdir(exist_ok=True,parents=True);path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
def txt(e):return ''.join(e.itertext()).strip()if e is not None else ''
def norm(s):m=re.fullmatch(r'([GH])0*(\d+)[A-Za-z]*',s);return m[1]+str(int(m[2])) if m else s
names='Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|1 Samuel|2 Samuel|1 Kings|2 Kings|1 Chronicles|2 Chronicles|Ezra|Nehemiah|Esther|Job|Psalms|Proverbs|Ecclesiastes|Song of Solomon|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|1 Corinthians|2 Corinthians|Galatians|Ephesians|Philippians|Colossians|1 Thessalonians|2 Thessalonians|1 Timothy|2 Timothy|Titus|Philemon|Hebrews|James|1 Peter|2 Peter|1 John|2 John|3 John|Jude|Revelation'.split('|')
step='Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam Ezk Dan Hos Jol Amo Oba Jon Mic Nam Hab Zep Hag Zec Mal Mat Mrk Luk Jhn Act Rom 1Co 2Co Gal Eph Php Col 1Th 2Th 1Ti 2Ti Tit Phm Heb Jas 1Pe 2Pe 1Jn 2Jn 3Jn Jud Rev'.split()
osis='Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov Eccl Song Isa Jer Lam Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev'.split()
alias={a.lower():i for i,n in enumerate(names)for a in[n,step[i],osis[i]]};alias.update({'psalm':18,'mar':40,'ez':25,'cant':21})
raw=json.loads((R/'scrollmapper_bible_databases/sources__en__KJV__KJV-osis.json').read_text())['books'];assert len(raw)==66
books=[{'id':i,'name':names[i],'code':step[i],'aliases':[osis[i]],'verses':[max(v['verse']for v in c['verses'])for c in b['chapters']]}for i,b in enumerate(raw)]
def ref_value(s):
 m=re.search(r'([1-3]?\s?[A-Za-z]+)[. ](\d+)[.:](\d+)',s)
 if not m:return None
 bi=alias.get(m[1].strip().lower());c,v=int(m[2]),int(m[3]);return [bi,c,v]if bi is not None and 0<c<=len(books[bi]['verses'])and 0<v<=books[bi]['verses'][c-1] else None
# Original-language passage tokens, not guessed English alignments. Exclude non-TR Greek variants.
original=collections.defaultdict(list)
for p in sorted((R/'STEPBible_STEPBible-Data').glob('Translators Amalgamated OT+NT__*.txt')):
 greek='TAGNT' in p.name
 for line in p.read_text(encoding='utf-8-sig').splitlines():
  f=line.split('\t');m=re.match(r'([1-3]?[A-Za-z]{2,3})\.(\d+)\.(\d+)#\S+?=(\S+)',f[0])
  if not m or len(f)<6:continue
  bi=alias.get(m[1].lower());c,v=int(m[2]),int(m[3]);kind=m[4]
  if bi is None or c<1 or c>len(books[bi]['verses'])or v<1 or v>books[bi]['verses'][c-1]:continue
  if greek:
   if 'TR' not in f[5].split('+'):continue
   # References explicitly marked as shifted relative to KJV are omitted, rather than misassigned.
   if '[' in f[0]:continue
   ids=list(dict.fromkeys(norm(x)for x in re.findall(r'G\d+[A-Za-z]*',f[3].split('=')[0])))
   word=re.sub(r'\s*\([^)]*\)\s*$','',f[1]);xl=re.search(r'\(([^)]+)\)\s*$',f[1]);morph=f[3].split('=',1)[-1];lemma=f[4].split('=')[0]
   original[(bi,c,v)].append({'w':word,'x':xl[1]if xl else'','s':ids,'m':morph,'g':f[2]})
  else:
   if re.split(r'[+(]',kind)[0]not in ['L','Q','R']:continue
   ids=list(dict.fromkeys(norm(x)for x in re.findall(r'H\d+[A-Za-z]*',f[4]) if int(re.search(r'\d+',x)[0])<9000))
   original[(bi,c,v)].append({'w':f[1],'x':f[2],'s':ids,'m':f[5],'g':f[3]})
# KJV OSIS English phrase tags are preserved as groups and multi-ID associations.
concordance=collections.defaultdict(list);tagged=0;verses_total=0
for bi,b in enumerate(raw):
 chapters=[]
 for c in b['chapters']:
  vv=[]
  for v in c['verses']:
   if v['verse']<1:continue
   verse_count=collections.Counter();verse_groups=set();tokens=[];group_sequence=[0]
   try:root=etree.fromstring(('<r>'+v['text']+'</r>').encode())
   except Exception:root=LH.fragment_fromstring(v['text'],create_parent='r')
   def walk(e,ids=None,added=False,morph=''):
    tag=etree.QName(e).localname if isinstance(e.tag,str) else ''
    if tag in ['note','title','milestone']:return
    if tag=='w':
     own=list(dict.fromkeys(norm(x)for x in re.findall(r'(?<!Morph:)strong:([GH]\d+)',e.get('lemma',''))));ids=own or ids;morph=e.get('morph','');group_sequence[0]+=1;group=e.get('src')or(e.get('type')if e.get('type','').startswith('x-split-')else str(group_sequence[0]));
     for sid in own:
      if (sid,group)not in verse_groups:verse_count[sid]+=1;verse_groups.add((sid,group))
    if tag=='transChange':added=True
    def emit(t):
     if t:tokens.append([t,ids or [],1 if added else 0,morph]if ids or added else[t])
    emit(e.text)
    for child in e:walk(child,ids,added,morph);emit(child.tail)
   walk(root)
   vv.append({'v':v['verse'],'t':tokens,'o':original.get((bi,c['chapter'],v['verse']),[])})
   for sid,count in verse_count.items():concordance[sid].append([bi,c['chapter'],v['verse'],count])
   tagged+=bool(verse_count);verses_total+=1
  chapters.append(vv)
 jwrite(OUT/'books'/f'{bi}.json',chapters)
jwrite(OUT/'catalog.json',{'books':books,'version':'2026-10-29.2','verses':verses_total,'taggedVerses':tagged,'sources':'sources.html'})
# Safe lexical markup, only explicit documented references become navigation links.
def h(s):return html.escape(s,quote=True)
def linktext(text):
 pattern=r'(?<!\w)(?:[1-3]\s?)?[A-Za-z]{2,12}[. ]\d+[.:]\d+(?:[–-]\d+)?'
 out='';last=0
 for m in re.finditer(pattern,text):
  out+=h(text[last:m.start()]);ref=ref_value(m[0]);out+=(f'<button class="lex-ref" data-bible-ref="{ref[0]},{ref[1]},{ref[2]}">{h(m[0])}</button>'if ref else h(m[0]));last=m.end()
 return out+h(text[last:])
def fragment(text):
 text=re.sub(r"<ref='[^']*'>",'<span>',text);text=text.replace('</ref>','</span>')
 try:root=LH.fragment_fromstring(text,create_parent='div')
 except Exception:return linktext(text)
 def render(e):
  tag=e.tag.lower()if isinstance(e.tag,str)else'';inside=linktext(e.text or'')+''.join(render(c)+linktext(c.tail or'')for c in e)
  if tag in['script','style']:return''
  if tag=='br':return'<br>'
  if tag in['b','strong','i','em','p','sub','sup']:return f'<{tag}>{inside}</{tag}>'
  return inside
 return render(root)
lex={};bdb={};bdb_to_strongs=collections.defaultdict(list);li={}
ns={'o':'http://openscriptures.github.com/morphhb/namespace'}
for e in etree.parse(str(R/'openscriptures_HebrewLexicon/LexicalIndex.xml')).xpath('//o:entry',namespaces=ns):
 x=e.find('{*}xref');w=e.find('{*}w');et=e.find('{*}etym');li[e.get('id')]={'bdb':x.get('bdb')if x is not None else None,'strong':x.get('strong')if x is not None else None,'word':txt(w),'translit':w.get('xlit','')if w is not None else'','etym':txt(et).split(', ')if et is not None else[],'kind':et.get('type')if et is not None else None}
 if x is not None and x.get('strong')and x.get('bdb'):
  for n in re.findall(r'\d+',x.get('strong')):bdb_to_strongs[x.get('bdb')].append('H'+str(int(n)))
def bdb_render(e):
 if not isinstance(e.tag,str):return ''
 tag=etree.QName(e).localname;inside=linktext(e.text or'')+''.join(bdb_render(c)+linktext(c.tail or'')for c in e if isinstance(c.tag,str)and etree.QName(c).localname!='status')
 if tag=='status':return''
 if tag=='sense':return f'<li><span class="sense-number">{h(e.get("n",""))}</span> {inside}</li>'
 if tag=='w':
  target=e.get('src');return f'<button class="lex-root hebrew" dir="rtl" data-lex-id="BDB:{h(target)}">{inside}</button>'if target else f'<bdi class="hebrew" dir="rtl">{inside}</bdi>'
 if tag=='ref':
  ref=ref_value(e.get('r',''));return f'<button class="lex-ref" data-bible-ref="{ref[0]},{ref[1]},{ref[2]}">{inside}</button>'if ref else inside
 if tag in['def','em']:return f'<em>{inside}</em>'
 return inside
for e in etree.parse(str(R/'openscriptures_HebrewLexicon/BrownDriverBriggs.xml')).xpath('//o:entry',namespaces=ns):
 # Preserve source sense hierarchy in nested lists.
 def render_entry(e):
  out=linktext(e.text or'');inlist=False
  for child in e:
   if not isinstance(child.tag,str):continue
   tag=etree.QName(child).localname
   if tag=='sense':
    if not inlist:out+='<ol class="sense-outline">';inlist=True
    out+=render_sense(child)
   else:
    if inlist:out+='</ol>';inlist=False
    out+=bdb_render(child)
   out+=linktext(child.tail or'')
  if inlist:out+='</ol>'
  return out
 def render_sense(e):return f'<li><span class="sense-number">{h(e.get("n",""))}</span> {render_entry(e)}</li>'
 bid=e.get('id');bdb[bid]={'id':'BDB:'+bid,'lemma':txt(e.find('{*}w')),'body':render_entry(e),'strongs':bdb_to_strongs[bid],'status':txt(e.find('{*}status'))}
for e in etree.parse(str(R/'openscriptures_HebrewLexicon/HebrewStrong.xml')).xpath('//o:entry',namespaces=ns):
 sid=e.get('id');w=e.find('{*}w');src=e.find('{*}source');roots=list(dict.fromkeys(x.get('src')for x in src.iter()if x.get('src')))if src is not None else[]
 def source_render(e):return h(e.text or'')+''.join((f'{h(c.get("src"))}'if c.get('src')else h(txt(c)))+h(c.tail or'')for c in e)if e is not None else''
 lex[sid]={'id':sid,'lemma':txt(w),'translit':w.get('xlit','')if w is not None else'','pron':w.get('pron','')if w is not None else'','pos':w.get('pos','')if w is not None else'','definition':txt(e.find('{*}meaning')),'derivation':source_render(src),'roots':roots,'usage':txt(e.find('{*}usage')),'source':'Open Scriptures Hebrew Lexicon / Strong'}
for lid,e in li.items():
 if not e['strong']:continue
 for n in re.findall(r'\d+',e['strong']):
  sid='H'+str(int(n))
  if sid not in lex:continue
  lex[sid].setdefault('bdb',[]).append(e['bdb'])
  if e['kind']=='sub':
   for rootid in e['etym']:
    target=li.get(rootid)
    if target and target['bdb']:lex[sid].setdefault('lexicalRoots',[]).append('BDB:'+target['bdb'])
# Greek Strong XML explicitly public domain. Retain root vs compare relationships separately.
r=etree.parse(str(R/'openscriptures_strongs/greek__StrongsGreekDictionaryXML_1.4__strongsgreek.xml'))
def greek_text(e):
 if e is None:return''
 out=e.text or''
 for c in e:
  if c.tag=='strongsref':out+=('G'if c.get('language')=='GREEK'else'H')+str(int(c.get('strongs')))
  elif c.tag=='greek':out+=c.get('unicode','')
  else:out+=txt(c)
  out+=c.tail or''
 return re.sub(r'\s+',' ',out).strip()
for e in r.xpath('//entry'):
 sid='G'+str(int(e.get('strongs')));g=e.find('greek');d=e.find('strongs_derivation');lex[sid]={'id':sid,'lemma':g.get('unicode','')if g is not None else'','translit':g.get('translit','')if g is not None else'','pron':e.find('pronunciation').get('strongs','')if e.find('pronunciation')is not None else'','definition':greek_text(e.find('strongs_def')),'derivation':greek_text(d),'roots':[('G'if x.get('language')=='GREEK'else'H')+str(int(x.get('strongs')))for x in d.findall('strongsref')]if d is not None else[],'related':[('G'if x.get('language')=='GREEK'else'H')+str(int(x.get('strongs')))for x in e.findall('see')],'usage':greek_text(e.find('kjv_def')),'source':'Strong Greek XML / Ulrik Petersen (public domain)'}
# TBESG contains its own senses, line breaks and contextual citations. Do not include TBESH restricted Meaning field.
for line in next((R/'STEPBible_STEPBible-Data').glob('Lexicons__TBESG*')).read_text().splitlines():
 f=line.split('\t')
 if len(f)<8 or not re.fullmatch(r'G\d+',f[0]):continue
 sid=norm(f[0]);entry=lex.setdefault(sid,{'id':sid,'lemma':f[3],'translit':f[4],'roots':[],'derivation':'','definition':'','source':'STEPBible TBESG'})
 if not entry.get('step'):
  body=fragment(f[7]);parts=re.split(r'<br>\s*(?:__)+',body,flags=re.I)
  entry['step']={'body':body if len(parts)==1 else '', 'outline':parts,'gloss':f[6],'pos':f[5]}
# Thayer independent CC0 edition; retain paragraph order and numbering.
root=LH.parse(str(R/'imbennyhim_Every-Promise-Thayers/thayers.html'))
for e in root.xpath('//article'):
 sn=e.xpath('.//span[@class="sn"]/text()');sid=sn[0]if sn else None
 if not sid or sid not in lex:continue
 lex[sid]['thayer']=[linktext(txt(p))for p in e.findall('p')]
# The BDB records live separately and are lazy loaded once. Shard Strong dictionaries and concordance.
jwrite(OUT/'bdb.json',bdb)
search=[]
for lang in ['H','G']:
 buckets=collections.defaultdict(dict);conc=collections.defaultdict(dict)
 for sid,e in lex.items():
  if sid.startswith(lang):buckets[int(sid[1:])//100][sid]=e;search.append([sid,e.get('lemma',''),e.get('translit',''),e.get('step',{}).get('gloss')or e.get('definition','')[:130]])
 for sid,rows in concordance.items():
  if sid.startswith(lang):conc[int(sid[1:])//100][sid]=rows
 for n,d in buckets.items():jwrite(OUT/'lex'/f'{lang}{n}.json',d)
 for n,d in conc.items():jwrite(OUT/'concordance'/f'{lang}{n}.json',d)
jwrite(OUT/'lex-index.json',search)
# Raw morphology expansions; source code meanings retained, displayed only for exact code matches.
morph={}
for p in (R/'STEPBible_STEPBible-Data').glob('Morphology codes__*.txt'):
 for line in p.read_text().splitlines():
  f=line.split('\t')
  if len(f)>1 and re.fullmatch(r'[A-Z][A-Za-z0-9:,+/ -]{0,35}',f[0])and f[1].strip()and f[0]!='Code':morph[f[0]]={'meaning':f[2]if len(f)>2 and f[2].strip()else f[1],'example':f[1]if len(f)>2 else''}
jwrite(OUT/'morphology.json',morph)
assets=[str(p.relative_to(ROOT))for p in sorted(OUT.rglob('*.json'))if p.name!='assets.json'];jwrite(OUT/'assets.json',{'version':'2026-10-29.2','files':assets,'bytes':sum((ROOT/p).stat().st_size for p in assets)})
print({'books':len(books),'chapters':sum(len(b['verses'])for b in books),'verses':verses_total,'tagged':tagged,'strongEntries':len(lex),'bdbEntries':len(bdb),'concordanceEntries':len(concordance),'assets':len(assets),'MB':round(sum(p.stat().st_size for p in OUT.rglob('*.json'))/1e6,2)})
assert verses_total==31102
