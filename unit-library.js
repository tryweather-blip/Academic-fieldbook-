/* Unit package validation and non-destructive library migration. */
const UnitLibrary=(function makeUnitTools(){
const key=s=>s.trim().replace(/\s+/g,' ').toLowerCase();
const unitKey=s=>key(s).replace(/^lesson\s+(\d+)$/,'unit $1');
const normalized=s=>s.replace(/\s+/g,' ').trim();
const types=['Lecture transcript','Required reading','Supplementary reading','Lecture slides','Personal notes','Study summary'];
// Course configurations are additive library data, not instructional packages.
const defaults=[
 {name:'Old Testament Survey',institution:'Christian Leaders Institute',code:'BIB 111',credits:3,unitCount:12,seed:'ot'},
 {name:'New Testament Survey',institution:'Christian Leaders Institute',code:'BIB 112',credits:3,edition:'2026',unitCount:12,seed:'nt'}
];
const codeKey=s=>key(s).replace(/\s/g,'');
const courseKey=s=>key(s).replace(/^([a-z]+)\s*(\d+)(?:\s*[-—–:]\s*|\s+)(?=\S)/,'$1 $2 ');
function aliases(c){
 const result=[courseKey(c.name)],cfg=c.configuration||defaults.find(d=>courseKey(d.name)===courseKey(c.name)||courseKey(d.code+' '+d.name)===courseKey(c.name));
 if(typeof cfg?.code==='string'&&typeof cfg?.name==='string')result.push(courseKey(cfg.name),courseKey(cfg.code+' '+cfg.name));
 return result;
}
function matches(c,name){return aliases(c).includes(courseKey(name))}
function findCourse(courses,name){const found=courses.filter(c=>matches(c,name));if(found.length>1)throw Error('Multiple courses match this name; resolve the duplicate before importing.');return found[0]}
function newId(rows,preferred,id){if(preferred&&!rows.some(r=>r.id===preferred))return preferred;for(let n=0;n<100;n++){const candidate=id();if(typeof candidate==='string'&&candidate&&!rows.some(r=>r.id===candidate))return candidate}throw Error('Unable to allocate unique ID')}
function validateConfiguration(p){
 if(!p||p.format!=='academic-fieldbook-course'||p.version!==1||!p.course||typeof p.course!=='object'||Array.isArray(p.course))throw Error('Invalid course configuration. Choose a version-1 Academic Fieldbook course file.');
 const c=p.course,out={};
 for(const k of ['name','institution','code']){if(typeof c[k]!=='string'||!c[k].trim()||c[k].length>200)throw Error('Invalid course '+k);out[k]=c[k].trim()}
 if(typeof c.credits!=='number'||!Number.isFinite(c.credits)||c.credits<0||c.credits>100)throw Error('Invalid course credits');
 if(!Number.isInteger(c.unitCount)||c.unitCount<1||c.unitCount>200)throw Error('Unit count must be an integer from 1 to 200');
 out.credits=c.credits;out.unitCount=c.unitCount;
 if(c.edition!==undefined){if(typeof c.edition!=='string'||!c.edition.trim()||c.edition.length>100)throw Error('Invalid course edition');out.edition=c.edition.trim()}
 return out;
}
function addStructure(d,cfg,id,{seed,strict=true}={}){
 let courses=d.courses.slice(),lessons=d.lessons.slice();
 const byCode=courses.filter(c=>typeof c.configuration?.code==='string'&&typeof c.configuration?.institution==='string'&&key(c.configuration.institution)===key(cfg.institution)&&codeKey(c.configuration.code)===codeKey(cfg.code));
 const byName=courses.filter(c=>matches(c,cfg.name)||aliases({...cfg,configuration:cfg}).includes(courseKey(c.name)));
 const found=[...new Set([...byCode,...byName])];
 if(found.length>1){if(strict)throw Error('Multiple courses match this configuration; no changes made.');return {state:d,added:0,created:false,courseId:null}}
 let c=found[0],created=!c;
 const {seed:ignored,...metadata}=cfg;
 if(c?.configuration){
  let prev;try{prev=validateConfiguration({format:'academic-fieldbook-course',version:1,course:c.configuration})}catch(e){if(strict)throw e;return {state:d,added:0,created:false,courseId:null}}
  if(['name','institution','code'].some(k=>key(prev[k])!==key(metadata[k]))||prev.credits!==metadata.credits||(prev.edition!==undefined&&metadata.edition!==undefined&&prev.edition!==metadata.edition)||(strict&&prev.unitCount!==metadata.unitCount)){
   if(strict)throw Error('Configuration conflicts with existing course metadata; no changes made.');
   // Conflicting identities are never merged or changed automatically.
   return {state:d,added:0,created:false,courseId:null};
  }
  metadata.unitCount=Math.max(metadata.unitCount,prev.unitCount);
 }
 if(!c){c={id:newId(courses,seed,id),name:cfg.name,configuration:metadata};courses.push(c)}
 else if(!c.configuration){const next={...c,configuration:metadata};courses=courses.map(x=>x===c?next:x);c=next}
 else if(c.configuration.edition===undefined&&metadata.edition!==undefined&&strict){const next={...c,configuration:{...c.configuration,edition:metadata.edition}};courses=courses.map(x=>x===c?next:x);c=next}
 let added=0;
 for(let n=1;n<=metadata.unitCount;n++){const name='Unit '+n;if(!lessons.some(l=>l.courseId===c.id&&unitKey(l.name)===key(name))){lessons.push({id:newId(lessons,seed?seed+n:null,id),courseId:c.id,name});added++}}
 return {state:{...d,courses,lessons},added,created,courseId:c.id,courseName:c.name};
}
function migrate(d,id){
 let state={...d,courses:d.courses.slice(),lessons:d.lessons.map(l=>({...l,name:l.name.replace(/^lesson\s+(\d+)$/i,'Unit $1')}))};
 for(const cfg of defaults)state=addStructure(state,cfg,id,{seed:cfg.seed,strict:false}).state;
 // Imported configurations are persisted in the existing course record and restored from backups.
 for(const c of state.courses){if(c.configuration&&!defaults.some(cfg=>matches(c,cfg.name))){
  let cfg;try{cfg=validateConfiguration({format:'academic-fieldbook-course',version:1,course:c.configuration})}catch{continue}
  state=addStructure(state,cfg,id,{strict:false}).state;
 }}
 const number=l=>{const m=/^unit (\d+)$/i.exec(l.name);return m?Number(m[1]):Infinity};
 const ordered=state.courses.flatMap(c=>state.lessons.filter(l=>l.courseId===c.id).sort((a,b)=>number(a)-number(b)));
 return {...state,lessons:ordered};
}
function prepareCourse(d,p,id){
 const cfg=validateConfiguration(p),r=addStructure(d,cfg,id);
 return {...r,state:migrate(r.state,id)};
}
function preparePackage(d,p,id){
 if(!p||p.format!=='academic-fieldbook-unit'||p.version!==1||typeof p.course!=='string'||!p.course.trim()||typeof p.unit!=='string'||!p.unit.trim()||!Array.isArray(p.resources)||!p.resources.length)throw Error('Invalid unit package. Choose an Academic Fieldbook unit JSON file, not a full backup.');
 const courseName=p.course.trim(),unitName=p.unit.trim().replace(/^lesson\s+(\d+)$/i,'Unit $1');
 if(p.resources.length>1000)throw Error('Package has too many resources.');
 const incoming=p.resources.map((r,i)=>{
 if(!r||typeof r.title!=='string'||!r.title.trim()||typeof r.content!=='string'||!r.content.trim()||!types.includes(r.type)||typeof (r.source??'')!=='string')throw Error('Invalid resource '+(i+1)+'. Nothing was imported.');
 return {title:r.title.trim(),type:r.type,source:(r.source??'').trim(),content:r.content};
 });
 let courses=d.courses.slice(),lessons=d.lessons.slice(),resources=d.resources.slice();
 let c=findCourse(courses,courseName);
 if(!c){c={id:id(),name:courseName};courses.push(c)}
 let l=lessons.find(l=>l.courseId===c.id&&unitKey(l.name)===unitKey(unitName));
 if(!l){l={id:id(),courseId:c.id,name:unitName};lessons.push(l)}
 let added=0,skipped=0,excluded=[];
 const seen=new Set(resources.filter(r=>r.lessonId===l.id).map(r=>normalized(r.content)));
 for(const r of incoming){const k=normalized(r.content);if(seen.has(k)){skipped++;excluded.push(r.title);continue}seen.add(k);resources.push({...r,id:id(),lessonId:l.id});added++;}
 return {state:migrate({...d,courses,lessons,resources},id),courseId:c.id,lessonId:l.id,courseName:c.name,unitName:l.name,added,skipped,excluded};
}
return {migrate,preparePackage,prepareCourse};
})();
